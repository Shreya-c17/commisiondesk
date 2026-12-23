from datetime import date, datetime, timezone
from decimal import Decimal
from sqlalchemy import select, delete, func
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from models import Employee, CommissionPlan, SalesRecord, PayoutBatch, CommissionStatement, ActivityLog, now
from schemas import PlanInput
from services.commission_engine import calculate, eligible_sales

def normalize(value):
    if isinstance(value, datetime) and value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value

def serialize(row, private=False):
    return {column.name: normalize(getattr(row, column.name)) for column in row.__table__.columns
            if private or column.name != "statement_token"}

def rows(db, model):
    return [serialize(row) for row in db.scalars(select(model).order_by(model.id))]

def get(db, model, identifier):
    row = db.get(model, identifier)
    if row is None:
        raise HTTPException(404, "Record not found")
    return row

def log(db, action, source, description):
    db.add(ActivityLog(action=action, source=source, description=description))

def commit(db):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Duplicate or conflicting record") from None

def save(db, model, data, source="rest", identifier=None):
    if model is Employee and data.assigned_plan_id is not None:
        get(db, CommissionPlan, data.assigned_plan_id)
    if model is SalesRecord:
        get(db, Employee, data.employee_id)
    row = get(db, model, identifier) if identifier is not None else model()
    for key, value in data.model_dump().items():
        setattr(row, key, value)
    db.add(row)
    log(db, "update" if identifier else "create", source, model.__name__)
    commit(db)
    return serialize(row, private=model is Employee and source == "rest")

def create_plan(db, data, source="rest"):
    version = db.scalar(select(func.max(CommissionPlan.version)).where(CommissionPlan.name == data.name)) or 0
    row = CommissionPlan(**data.model_dump(), version=version+1, status="draft")
    db.add(row)
    log(db, "create_plan", source, data.name)
    commit(db)
    return serialize(row)

def update_plan(db, identifier, data, source="rest"):
    row = get(db, CommissionPlan, identifier)
    if row.status != "draft":
        return create_plan(db, data, source)
    for key, value in data.model_dump().items():
        setattr(row, key, value)
    log(db, "update_plan", source, data.name)
    commit(db)
    return serialize(row)

def activate_plan(db, identifier):
    row = get(db, CommissionPlan, identifier)
    row.status = "active"
    log(db, "activate_plan", "rest", row.name)
    commit(db)
    return serialize(row)

def import_sales(db, items, source="rest"):
    ids = [item.deal_id for item in items]
    if len(ids) != len(set(ids)):
        raise HTTPException(409, "Duplicate deal ID in import")
    for item in items:
        get(db, Employee, item.employee_id)
        db.add(SalesRecord(**item.model_dump()))
    log(db, "import_sales", source, f"Imported {len(items)} sales")
    commit(db)
    return {"imported": len(items)}

def month_bounds(month):
    try:
        start = date.fromisoformat(month + "-01")
        end = date(start.year + (start.month == 12), start.month % 12 + 1, 1)
        return start, end
    except ValueError:
        raise HTTPException(422, "Invalid month") from None

def batch_details(db, batch):
    statements = db.scalars(select(CommissionStatement).where(CommissionStatement.payout_batch_id == batch.id).order_by(CommissionStatement.employee_id))
    return {**serialize(batch), "statements": [serialize(s) for s in statements]}

def calculate_month(db, month, approve=False):
    start, end = month_bounds(month)
    batch = db.scalar(select(PayoutBatch).where(PayoutBatch.month == month).with_for_update())
    if batch and batch.status == "approved":
        return batch_details(db, batch)
    if batch is None:
        if approve:
            raise HTTPException(404, "Calculate the month before approval")
        batch = PayoutBatch(month=month, status="draft", total_amount=0)
        db.add(batch)
        try:
            db.flush()
        except IntegrityError:
            db.rollback()
            raise HTTPException(409, "Batch already exists; retry") from None
    db.execute(delete(CommissionStatement).where(CommissionStatement.payout_batch_id == batch.id))
    total = Decimal(0)
    for employee in db.scalars(select(Employee).where(Employee.active.is_(True))):
        if employee.assigned_plan_id is None:
            continue
        assigned = get(db, CommissionPlan, employee.assigned_plan_id)
        plan = db.scalar(select(CommissionPlan).where(
            CommissionPlan.name == assigned.name, CommissionPlan.status == "active",
            CommissionPlan.effective_date < end).order_by(CommissionPlan.effective_date.desc(), CommissionPlan.version.desc()).limit(1))
        if plan is None:
            continue
        sales = list(db.scalars(select(SalesRecord).where(SalesRecord.employee_id == employee.id,
            SalesRecord.sale_date >= start, SalesRecord.sale_date < end)))
        values = calculate(eligible_sales(sales, plan), plan)
        snapshot = {"employee_name": employee.name, "plan_id": plan.id,
                    "plan": PlanInput.model_validate(serialize(plan), extra="ignore").model_dump(mode="json"),
                    "deals": [{"deal_id": s.deal_id, "amount": str(s.amount), "payment_status": s.payment_status} for s in sales]}
        db.add(CommissionStatement(employee_id=employee.id, payout_batch_id=batch.id,
            policy_version=plan.version, calculation_snapshot=snapshot, **values))
        total += values["total_commission"]
    batch.total_amount = total
    if approve:
        batch.status = "approved"
        batch.approved_at = now()
    log(db, "approve_batch" if approve else "calculate_batch", "rest", month)
    commit(db)
    return batch_details(db, batch)

def summary(db):
    return {"employees": db.scalar(select(func.count()).select_from(Employee)),
            "sales_total": db.scalar(select(func.coalesce(func.sum(SalesRecord.amount), 0)).where(SalesRecord.payment_status != "cancelled")),
            "approved_payouts": db.scalar(select(func.coalesce(func.sum(PayoutBatch.total_amount), 0)).where(PayoutBatch.status == "approved")),
            "draft_payouts": db.scalar(select(func.coalesce(func.sum(PayoutBatch.total_amount), 0)).where(PayoutBatch.status == "draft"))}



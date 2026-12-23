import csv
import io
import os
import secrets
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from database import get_db
from models import Employee, CommissionPlan, SalesRecord, PayoutBatch, CommissionStatement, ActivityLog
from schemas import EmployeeInput, PlanInput, SaleInput, Simulation, MonthInput
from services.business import *
from services.commission_engine import calculate

def admin(x_admin_key: str = Header(default="")):
    key = os.getenv("ADMIN_KEY", "")
    if not key or not secrets.compare_digest(x_admin_key, key):
        raise HTTPException(401, "Admin key required")

router = APIRouter(prefix="/api", dependencies=[Depends(admin)])
public = APIRouter(prefix="/api")

@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return summary(db)

@router.get("/employees")
def employees(db: Session = Depends(get_db)):
    return [serialize(e, private=True) for e in db.scalars(select(Employee).order_by(Employee.id))]

@router.post("/employees", status_code=201)
def employee_create(data: EmployeeInput, db: Session = Depends(get_db)):
    return save(db, Employee, data)

@router.get("/employees/{identifier}")
def employee_read(identifier: int, db: Session = Depends(get_db)):
    return serialize(get(db, Employee, identifier), private=True)

@router.put("/employees/{identifier}")
def employee_update(identifier: int, data: EmployeeInput, db: Session = Depends(get_db)):
    return save(db, Employee, data, identifier=identifier)

@router.delete("/employees/{identifier}")
def employee_delete(identifier: int, db: Session = Depends(get_db)):
    employee = get(db, Employee, identifier)
    employee.active = False
    log(db, "deactivate_employee", "rest", str(identifier))
    commit(db)
    return {"active": False}

@router.get("/plans")
def plans(db: Session = Depends(get_db)):
    return rows(db, CommissionPlan)

@router.post("/plans", status_code=201)
def plan_create(data: PlanInput, db: Session = Depends(get_db)):
    return create_plan(db, data)

@router.put("/plans/{identifier}")
def plan_update(identifier: int, data: PlanInput, db: Session = Depends(get_db)):
    return update_plan(db, identifier, data)

@router.post("/plans/{identifier}/activate")
def plan_activate(identifier: int, db: Session = Depends(get_db)):
    return activate_plan(db, identifier)

@router.get("/sales")
def sales(db: Session = Depends(get_db)):
    return rows(db, SalesRecord)

@router.post("/sales", status_code=201)
def sale_create(data: SaleInput, db: Session = Depends(get_db)):
    return save(db, SalesRecord, data)

@router.put("/sales/{identifier}")
def sale_update(identifier: int, data: SaleInput, db: Session = Depends(get_db)):
    return save(db, SalesRecord, data, identifier=identifier)

@router.post("/sales/import")
def sales_import(data: list[SaleInput], db: Session = Depends(get_db)):
    return import_sales(db, data)

@router.post("/commissions/simulate")
def simulate(data: Simulation):
    return calculate(data.eligible_sales, data.plan)

@router.post("/commissions/calculate")
def monthly(data: MonthInput, db: Session = Depends(get_db)):
    return calculate_month(db, data.month)

@router.get("/payouts")
def payouts(db: Session = Depends(get_db)):
    return rows(db, PayoutBatch)

@router.get("/payouts/{identifier}")
def payout(identifier: int, db: Session = Depends(get_db)):
    return batch_details(db, get(db, PayoutBatch, identifier))

@router.post("/payouts/{identifier}/approve")
def approve(identifier: int, db: Session = Depends(get_db)):
    return calculate_month(db, get(db, PayoutBatch, identifier).month, approve=True)

@router.get("/payouts/{identifier}/export")
def export(identifier: int, db: Session = Depends(get_db)):
    batch = get(db, PayoutBatch, identifier)
    if batch.status != "approved":
        raise HTTPException(409, "Approve payout first")
    output = io.StringIO()
    fields = ["employee_id", "policy_version", "eligible_sales", "base_commission", "additional_commission", "bonus", "total_commission"]
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(batch_details(db, batch)["statements"])
    return Response(output.getvalue(), media_type="text/csv", headers={"Content-Disposition": f'attachment; filename="payout-{batch.month}.csv"'})

@public.get("/statements/{token}")
def statement(token: str, db: Session = Depends(get_db)):
    employee = db.scalar(select(Employee).where(Employee.statement_token == token))
    if employee is None:
        raise HTTPException(404, "Statement not found")
    records = db.execute(select(CommissionStatement, PayoutBatch.month).join(PayoutBatch).where(
        CommissionStatement.employee_id == employee.id, PayoutBatch.status == "approved"))
    return {"employee": employee.name, "statements": [{**serialize(s), "month": month} for s, month in records]}

@router.get("/activity")
def activity(db: Session = Depends(get_db)):
    return [serialize(row) for row in db.scalars(select(ActivityLog).order_by(ActivityLog.id.desc()).limit(50))]


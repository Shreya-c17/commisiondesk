from datetime import date
from decimal import Decimal
from sqlalchemy import select
from database import Base, engine, SessionLocal
from models import Employee, CommissionPlan, SalesRecord, PayoutBatch, ActivityLog
from services.business import calculate_month

EMPLOYEES = [
    ("Priya Sharma", "priya.sharma@example.com", "Enterprise Account Manager", 1200000, "Avery Stone"),
    ("Rahul Mehta", "rahul.mehta@example.com", "Business Development Manager", 850000, "Jordan Lee"),
    ("Sneha Rao", "sneha.rao@example.com", "Senior Account Executive", 1000000, "Riley Chen"),
    ("Arjun Nair", "arjun.nair@example.com", "Channel Sales Executive", 750000, "Morgan Vale"),
    ("Vikram Kapoor", "vikram.kapoor@example.com", "Strategic Accounts Lead", 1500000, "Casey Brooks"),
]

# Each customer, value, collection status and day is synthetic.
DECEMBER = [
    [("Meridian Forge Systems", 720000, "paid", 3), ("Saffron Circuit Solutions", 380000, "paid", 10), ("Bluecrest Logistics", 260000, "pending", 18)],
    [("Indigo Bridge Technologies", 465000, "paid", 4), ("NavaPeak Packaging", 320000, "pending", 12), ("Silver Banyan Foods", 145000, "cancelled", 19)],
    [("Cedarline Automation", 580000, "paid", 5), ("Asterloom Textiles", 490000, "paid", 14), ("Riverstone Materials", 225000, "pending", 21)],
    [("Lotus Ridge Distribution", 360000, "paid", 2), ("Ivory Gate Engineering", 290000, "paid", 11), ("Monsoon Grid Services", 180000, "cancelled", 17)],
    [("Amberfield Infrastructure", 850000, "paid", 6), ("Kaveri Cloud Systems", 510000, "paid", 15), ("Northstar Alloy Works", 420000, "pending", 22)],
]

NOVEMBER = [
    ("Coralwave Industrial", "Jade Harbor Solutions", 620000, 430000),
    ("Cobalt Meadow Trading", "Pinecrest Components", 390000, 240000),
    ("TerraVine Analytics", "Horizon Loom Systems", 520000, 340000),
    ("Marigold Supply Co", "Quartzleaf Engineering", 280000, 225000),
    ("Evergreen Axis Networks", "Suncrest Fabrication", 780000, 480000),
]

SEED_ACTION = "initialize_synthetic_demo"

def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        initialized = db.scalar(select(ActivityLog.id).where(ActivityLog.action == SEED_ACTION))
        if not initialized:
            plans = []
            for old_name, name, rate, threshold, extra, target, bonus in [
                ("Demo Growth", "Enterprise Growth Incentive", "0.05", 500000, "0.08", 1000000, 15000),
                ("Demo Standard", "Core Sales Commission", "0.04", None, "0", None, 0),
            ]:
                plan = db.scalar(select(CommissionPlan).where(CommissionPlan.name == name, CommissionPlan.version == 1))
                legacy = db.scalar(select(CommissionPlan).where(CommissionPlan.name == old_name, CommissionPlan.version == 1))
                if plan is None and legacy is not None:
                    # Rename the whole family so version selection and employee assignments remain valid.
                    family = list(db.scalars(select(CommissionPlan).where(CommissionPlan.name == old_name)))
                    conflict = db.scalar(select(CommissionPlan.id).where(CommissionPlan.name == name))
                    if conflict is None:
                        for version in family:
                            version.name = name
                    plan = legacy
                if plan is None:
                    plan = CommissionPlan(name=name, version=1, base_rate=Decimal(rate), threshold=threshold,
                        additional_rate=Decimal(extra), bonus_target=target, bonus_amount=bonus,
                        effective_date=date(2026, 1, 1), payment_required=True, status="active")
                    db.add(plan)
                plans.append(plan)
            db.flush()
            for index, (name, email, role, target, _legacy_name) in enumerate(EMPLOYEES):
                employee = db.scalar(select(Employee).where(Employee.email == email))
                legacy = db.scalar(select(Employee).where(Employee.email == f"demo{index+1}@example.test"))
                if employee is None and legacy is not None:
                    employee = legacy
                    employee.name = name
                    employee.email = email
                    employee.role = role
                    employee.monthly_target = target
                elif employee is None:
                    employee = Employee(name=name, email=email, role=role, monthly_target=target,
                                        assigned_plan_id=plans[index % 2].id, active=True)
                    db.add(employee)
                db.flush()
                for deal, (customer, amount, status, day) in enumerate(DECEMBER[index]):
                    deal_id = f"DEMO-{index+1}-{deal+1}"
                    record = db.scalar(select(SalesRecord).where(SalesRecord.deal_id == deal_id))
                    if record is None:
                        db.add(SalesRecord(deal_id=deal_id, employee_id=employee.id,
                            customer_name=customer, amount=amount, payment_status=status,
                            sale_date=date(2026, 12, day)))
                    elif record.customer_name == f"Fictional Customer {index+1}-{deal+1}":
                        record.customer_name = customer
                        record.amount = amount
                        record.payment_status = status
                        record.sale_date = date(2026, 12, day)
                first, second, first_amount, second_amount = NOVEMBER[index]
                for deal, (customer, amount, day) in enumerate([(first, first_amount, 7+index), (second, second_amount, 19+index)]):
                    deal_id = f"DEMO-NOV-2026-{index+1}-{deal+1}"
                    if db.scalar(select(SalesRecord.id).where(SalesRecord.deal_id == deal_id)) is None:
                        db.add(SalesRecord(deal_id=deal_id, employee_id=employee.id, customer_name=customer,
                            amount=amount, payment_status="paid", sale_date=date(2026, 11, day)))
            db.add(ActivityLog(action=SEED_ACTION, source="seed",
                description="Initialized fictional Indian B2B sales team, policies and historical deals"))
            db.commit()
            db.expire_all()
        # Never overwrite an existing reviewed or approved payout; initialize absent periods only.
        for month, approve in [("2026-11", True), ("2026-12", False)]:
            batch = db.scalar(select(PayoutBatch).where(PayoutBatch.month == month))
            if batch is None:
                calculate_month(db, month)
                if approve:
                    calculate_month(db, month, approve=True)
            elif not initialized and batch.status == "draft":
                calculate_month(db, month)


        # A previously approved December batch must remain frozen. In that case,
        # populate a separate earlier period so the approval demo is still usable.
        december = db.scalar(select(PayoutBatch).where(PayoutBatch.month == "2026-12"))
        october = db.scalar(select(PayoutBatch).where(PayoutBatch.month == "2026-10"))
        if december and december.status == "approved" and october is None:
            for index, (_, email, _, _, _) in enumerate(EMPLOYEES):
                employee = db.scalar(select(Employee).where(Employee.email == email))
                if employee is None:
                    continue
                deal_id = f"DEMO-OCT-2026-{index+1}"
                if db.scalar(select(SalesRecord.id).where(SalesRecord.deal_id == deal_id)) is None:
                    customer = ["Copperleaf Instruments", "Bayline Renewables", "Maple Forge Services",
                                "Juniper Freight Systems", "Crescent Axis Networks"][index]
                    db.add(SalesRecord(deal_id=deal_id, employee_id=employee.id, customer_name=customer,
                        amount=Decimal(350000 + index * 125000), payment_status="paid",
                        sale_date=date(2026, 10, 8 + index)))
            db.commit()
            db.expire_all()
            calculate_month(db, "2026-10")

if __name__ == "__main__":
    seed()
    print("Demo seed complete")






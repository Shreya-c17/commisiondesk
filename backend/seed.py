from datetime import date
from sqlalchemy import select
from database import Base, engine, SessionLocal
from models import Employee, CommissionPlan, SalesRecord

def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        for name, rate, threshold, extra, target, bonus in [
            ("Demo Growth", "0.05", 500000, "0.08", 1000000, 15000),
            ("Demo Standard", "0.04", None, "0", None, 0)]:
            plan = db.scalar(select(CommissionPlan).where(CommissionPlan.name == name, CommissionPlan.version == 1))
            if plan is None:
                db.add(CommissionPlan(name=name, version=1, base_rate=rate, threshold=threshold,
                    additional_rate=extra, bonus_target=target, bonus_amount=bonus,
                    effective_date=date(2026, 1, 1), payment_required=True, status="active"))
        db.flush()
        plans = list(db.scalars(select(CommissionPlan).where(CommissionPlan.name.in_(["Demo Growth", "Demo Standard"]), CommissionPlan.version == 1).order_by(CommissionPlan.id)))
        for index, name in enumerate(["Avery Stone", "Jordan Lee", "Riley Chen", "Morgan Vale", "Casey Brooks"]):
            email = f"demo{index+1}@example.test"
            employee = db.scalar(select(Employee).where(Employee.email == email))
            if employee is None:
                employee = Employee(name=name, email=email, role="Sales Executive", monthly_target=1000000,
                                    assigned_plan_id=plans[index % 2].id, active=True)
                db.add(employee)
                db.flush()
            for deal in range(3):
                deal_id = f"DEMO-{index+1}-{deal+1}"
                if db.scalar(select(SalesRecord.id).where(SalesRecord.deal_id == deal_id)) is None:
                    db.add(SalesRecord(deal_id=deal_id, employee_id=employee.id,
                        customer_name=f"Fictional Customer {index+1}-{deal+1}", amount=200000+index*100000+deal*50000,
                        payment_status=["paid", "pending", "cancelled"][deal], sale_date=date(2026,12,deal+1)))
        db.commit()

if __name__ == "__main__":
    seed()
    print("Demo seed complete")


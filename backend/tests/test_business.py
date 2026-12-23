from datetime import date
from decimal import Decimal
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi import HTTPException
from database import Base
from models import Employee, CommissionPlan, SalesRecord
from schemas import SaleInput
from services.business import save, calculate_month

def test_duplicate_and_immutable():
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as db:
        plan = CommissionPlan(name="Test", version=1, base_rate=Decimal(".05"), additional_rate=0,
            bonus_amount=0, effective_date=date(2026,1,1), status="active", payment_required=True)
        db.add(plan)
        db.flush()
        employee = Employee(name="Demo", email="demo@example.test", role="Sales", monthly_target=1000, assigned_plan_id=plan.id)
        db.add(employee)
        db.commit()
        sale = SaleInput(deal_id="D1", employee_id=employee.id, customer_name="Demo", amount=1000,
                        payment_status="paid", sale_date=date(2026,12,1))
        record = save(db, SalesRecord, sale)
        with pytest.raises(HTTPException) as err:
            save(db, SalesRecord, sale)
        assert err.value.status_code == 409
        assert calculate_month(db, "2026-12")["total_amount"] == 50
        save(db, SalesRecord, sale.model_copy(update={"amount": Decimal(2000)}), identifier=record["id"])
        assert calculate_month(db, "2026-12")["total_amount"] == 100
        approved = calculate_month(db, "2026-12", approve=True)
        save(db, SalesRecord, sale.model_copy(update={"amount": Decimal(3000)}), identifier=record["id"])
        assert calculate_month(db, "2026-12") == approved


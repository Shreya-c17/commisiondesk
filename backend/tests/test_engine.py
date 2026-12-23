from datetime import date
from decimal import Decimal
from types import SimpleNamespace
import pytest
from schemas import PlanInput
from services.commission_engine import calculate, eligible_sales

plan = PlanInput(name="Growth", base_rate="0.05", threshold=500000, additional_rate="0.08",
                 bonus_target=1000000, bonus_amount=15000, effective_date=date(2026,1,1))

@pytest.mark.parametrize("amount,expected", [(400000,20000),(500000,25000),(700000,41000),(1000000,80000),(1200000,96000)])
def test_progressive(amount, expected):
    assert calculate(Decimal(amount), plan)["total_commission"] == expected

def test_fixed():
    fixed = PlanInput(name="Fixed", base_rate="0.04", effective_date=date(2026,1,1))
    assert calculate(Decimal(100000), fixed)["total_commission"] == 4000

def test_eligibility():
    sales = [SimpleNamespace(amount=Decimal(100), payment_status=status) for status in ["paid","pending","cancelled"]]
    assert eligible_sales(sales, plan) == 100
    assert eligible_sales(sales, plan.model_copy(update={"payment_required":False})) == 200


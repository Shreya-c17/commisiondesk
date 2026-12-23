from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator

Money = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=2)]
Rate = Annotated[Decimal, Field(ge=0, le=1, max_digits=7, decimal_places=6)]
Name = Annotated[str, Field(min_length=1, max_length=200)]

class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")

class PlanInput(Input):
    name: Name
    base_rate: Rate
    threshold: Money | None = None
    additional_rate: Rate = Decimal(0)
    bonus_target: Money | None = None
    bonus_amount: Money = Decimal(0)
    payment_required: bool = True
    effective_date: date

    @model_validator(mode="after")
    def validate_tiers(self):
        if self.additional_rate and not self.threshold:
            raise ValueError("A positive threshold is required for an additional rate")
        if self.bonus_amount and not self.bonus_target:
            raise ValueError("A positive bonus target is required")
        return self

class EmployeeInput(Input):
    name: Name
    email: Annotated[str, Field(min_length=3, max_length=320, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")]
    role: Annotated[str, Field(min_length=1, max_length=100)]
    monthly_target: Money
    assigned_plan_id: int | None = None
    active: bool = True

class SaleInput(Input):
    deal_id: Annotated[str, Field(min_length=1, max_length=100)]
    employee_id: int
    customer_name: Name
    amount: Money
    payment_status: Literal["paid", "pending", "cancelled"]
    sale_date: date

class Simulation(Input):
    plan: PlanInput
    eligible_sales: Money

class MonthInput(Input):
    month: Annotated[str, Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]


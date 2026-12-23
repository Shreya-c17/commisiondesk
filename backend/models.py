from datetime import datetime, timezone
from secrets import token_urlsafe
from sqlalchemy import String, Numeric, Boolean, Date, DateTime, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

def now():
    return datetime.now(timezone.utc)

class Employee(Base):
    __tablename__ = "employees"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    email: Mapped[str] = mapped_column(String(320), unique=True)
    role: Mapped[str] = mapped_column(String(100))
    monthly_target = mapped_column(Numeric(18,2), nullable=False)
    assigned_plan_id: Mapped[int | None] = mapped_column(ForeignKey("commission_plans.id"))
    active: Mapped[bool] = mapped_column(default=True)
    statement_token: Mapped[str] = mapped_column(String(100), unique=True, default=lambda: token_urlsafe(32))

class CommissionPlan(Base):
    __tablename__ = "commission_plans"
    __table_args__ = (UniqueConstraint("name", "version"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    version: Mapped[int] = mapped_column(default=1)
    base_rate = mapped_column(Numeric(10,6), nullable=False)
    threshold = mapped_column(Numeric(18,2))
    additional_rate = mapped_column(Numeric(10,6), nullable=False)
    bonus_target = mapped_column(Numeric(18,2))
    bonus_amount = mapped_column(Numeric(18,2), nullable=False)
    payment_required: Mapped[bool] = mapped_column(default=True)
    effective_date = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft")

class SalesRecord(Base):
    __tablename__ = "sales_records"
    id: Mapped[int] = mapped_column(primary_key=True)
    deal_id: Mapped[str] = mapped_column(String(100), unique=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    customer_name: Mapped[str] = mapped_column(String(200))
    amount = mapped_column(Numeric(18,2), nullable=False)
    payment_status: Mapped[str] = mapped_column(String(20))
    sale_date = mapped_column(Date, nullable=False)

class PayoutBatch(Base):
    __tablename__ = "payout_batches"
    id: Mapped[int] = mapped_column(primary_key=True)
    month: Mapped[str] = mapped_column(String(7), unique=True)
    status: Mapped[str] = mapped_column(String(20), default="draft")
    total_amount = mapped_column(Numeric(18,2), nullable=False, default=0)
    approved_at = mapped_column(DateTime(timezone=True))

class CommissionStatement(Base):
    __tablename__ = "commission_statements"
    __table_args__ = (UniqueConstraint("employee_id", "payout_batch_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"))
    payout_batch_id: Mapped[int] = mapped_column(ForeignKey("payout_batches.id"))
    policy_version: Mapped[int] = mapped_column()
    eligible_sales = mapped_column(Numeric(18,2), nullable=False)
    base_commission = mapped_column(Numeric(18,2), nullable=False)
    additional_commission = mapped_column(Numeric(18,2), nullable=False)
    bonus = mapped_column(Numeric(18,2), nullable=False)
    total_commission = mapped_column(Numeric(18,2), nullable=False)
    calculation_snapshot = mapped_column(JSON, nullable=False)

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    action: Mapped[str] = mapped_column(String(100))
    source: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(String(500))
    timestamp = mapped_column(DateTime(timezone=True), default=now, nullable=False)


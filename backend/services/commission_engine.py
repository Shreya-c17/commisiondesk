from decimal import Decimal, ROUND_HALF_UP

ZERO = Decimal("0")
CENT = Decimal("0.01")

def money(value):
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

def eligible_sales(records, plan):
    return sum((record.amount for record in records
                if record.payment_status != "cancelled"
                and (not plan.payment_required or record.payment_status == "paid")), ZERO)

def calculate(amount, plan):
    threshold = plan.threshold
    base_sales = min(amount, threshold) if threshold is not None else amount
    excess = max(ZERO, amount - threshold) if threshold is not None else ZERO
    base = money(base_sales * plan.base_rate)
    additional = money(excess * plan.additional_rate)
    bonus = money(plan.bonus_amount if plan.bonus_target is not None and amount >= plan.bonus_target else ZERO)
    return dict(eligible_sales=money(amount), base_commission=base,
                additional_commission=additional, bonus=bonus,
                total_commission=base + additional + bonus)


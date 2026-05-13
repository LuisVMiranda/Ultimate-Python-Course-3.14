from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP


PERCENT = Decimal("0.1")


def percent_of_income(amount: Decimal, income: Decimal) -> Decimal:
    if income <= Decimal("0.00"):
        raise ValueError("income must be greater than zero")
    return ((amount / income) * Decimal("100")).quantize(PERCENT, rounding=ROUND_HALF_UP)


def compare_to_target(actual_percent: Decimal, target_percent: Decimal) -> str:
    difference = (actual_percent - target_percent).quantize(PERCENT, rounding=ROUND_HALF_UP)
    if difference > Decimal("0.0"):
        return f"{difference}% above target"
    if difference < Decimal("0.0"):
        return f"{abs(difference)}% below target"
    return "on target"


if __name__ == "__main__":
    income = Decimal("3200.00")
    housing = Decimal("1200.00")
    housing_percent = percent_of_income(housing, income)
    print(housing_percent)
    print(compare_to_target(housing_percent, Decimal("35.0")))
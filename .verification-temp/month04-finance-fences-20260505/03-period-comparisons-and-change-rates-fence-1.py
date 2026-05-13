from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

MONEY_PLACES = Decimal("0.01")
PERCENT_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class PeriodComparison:
    previous: Decimal
    current: Decimal
    absolute_change: Decimal
    percent_change: Decimal | None
    direction: str


def compare_periods(previous: Decimal, current: Decimal) -> PeriodComparison:
    change = (current - previous).quantize(MONEY_PLACES)
    if change > Decimal("0.00"):
        direction = "increase"
    elif change < Decimal("0.00"):
        direction = "decrease"
    else:
        direction = "unchanged"

    percent: Decimal | None
    if previous == Decimal("0.00"):
        percent = None
    else:
        percent = ((change / previous) * Decimal("100")).quantize(PERCENT_PLACES, rounding=ROUND_HALF_UP)

    return PeriodComparison(
        previous=previous,
        current=current,
        absolute_change=change,
        percent_change=percent,
        direction=direction,
    )


comparison = compare_periods(Decimal("300.00"), Decimal("345.00"))
print(comparison.direction, comparison.absolute_change, comparison.percent_change)
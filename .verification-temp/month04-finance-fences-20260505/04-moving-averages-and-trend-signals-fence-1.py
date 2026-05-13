from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class MovingAveragePoint:
    month: str
    total: Decimal
    average: Decimal | None
    signal: str


def moving_average_points(monthly_totals: dict[str, Decimal], window: int = 3) -> list[MovingAveragePoint]:
    if window < 2:
        raise ValueError("window must be at least 2")

    points: list[MovingAveragePoint] = []
    ordered_months = sorted(monthly_totals)
    for index, month in enumerate(ordered_months):
        total = monthly_totals[month]
        if index + 1 < window:
            points.append(MovingAveragePoint(month, total, None, "not enough history"))
            continue

        window_months = ordered_months[index + 1 - window : index + 1]
        window_total = sum((monthly_totals[item] for item in window_months), Decimal("0.00"))
        average = (window_total / Decimal(window)).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        if total > average:
            signal = "above moving average"
        elif total < average:
            signal = "below moving average"
        else:
            signal = "matches moving average"
        points.append(MovingAveragePoint(month, total, average, signal))
    return points


totals = {
    "2026-01": Decimal("420.00"),
    "2026-02": Decimal("460.00"),
    "2026-03": Decimal("520.00"),
    "2026-04": Decimal("480.00"),
}

for point in moving_average_points(totals):
    print(point.month, point.average, point.signal)
from __future__ import annotations

from dataclasses import dataclass
from statistics import StatisticsError, fmean, median, multimode


PURCHASES = [
    {"plan": "Starter", "region": "North", "amount": 19.0},
    {"plan": "Starter", "region": "North", "amount": 21.0},
    {"plan": "Pro", "region": "South", "amount": 49.0},
    {"plan": "Pro", "region": "South", "amount": 51.0},
    {"plan": "Enterprise", "region": "West", "amount": 299.0},
    {"plan": "Starter", "region": "West", "amount": 18.0},
]


@dataclass(frozen=True)
class Summary:
    count: int
    mean: float
    median: float
    minimum: float
    maximum: float
    common_plans: tuple[str, ...]
    warning: str | None


def summarize_purchases(rows: list[dict[str, object]]) -> Summary:
    if not rows:
        raise ValueError("At least one purchase row is required.")

    amounts: list[float] = []
    plans: list[str] = []
    for row in rows:
        amount = float(row["amount"])
        if amount < 0:
            raise ValueError("Purchase amounts cannot be negative.")
        amounts.append(amount)
        plans.append(str(row["plan"]))

    average = fmean(amounts)
    middle = median(amounts)
    warning = None
    if average > middle * 1.5:
        warning = "Mean is much higher than median; check skew or premium purchases."

    return Summary(
        count=len(amounts),
        mean=round(average, 2),
        median=round(middle, 2),
        minimum=min(amounts),
        maximum=max(amounts),
        common_plans=tuple(multimode(plans)),
        warning=warning,
    )


def explain_summary(summary: Summary) -> str:
    parts = [
        f"Reviewed {summary.count} purchases.",
        f"Mean purchase amount is ${summary.mean:.2f}.",
        f"Median purchase amount is ${summary.median:.2f}.",
        f"Observed range is ${summary.minimum:.2f} to ${summary.maximum:.2f}.",
        f"Most common plan value(s): {', '.join(summary.common_plans)}.",
    ]
    if summary.warning:
        parts.append(f"Caveat: {summary.warning}")
    return " ".join(parts)


if __name__ == "__main__":
    report = summarize_purchases(PURCHASES)
    print(explain_summary(report))

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Expense:
    spent_on: date
    category: str
    amount: Decimal

    @property
    def month_key(self) -> str:
        return f"{self.spent_on.year:04d}-{self.spent_on.month:02d}"


def month_range(start: str, end: str) -> list[str]:
    start_year, start_month = [int(part) for part in start.split("-")]
    end_year, end_month = [int(part) for part in end.split("-")]
    months: list[str] = []
    year, month = start_year, start_month
    while (year, month) <= (end_year, end_month):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year += 1
            month = 1
    return months


def summarize_by_month_and_category(
    expenses: list[Expense],
    start_month: str,
    end_month: str,
) -> dict[str, dict[str, Decimal]]:
    grouped: dict[str, dict[str, Decimal]] = {
        month: defaultdict(lambda: Decimal("0.00")) for month in month_range(start_month, end_month)
    }
    allowed_months = set(grouped)
    for expense in expenses:
        if expense.month_key not in allowed_months:
            raise ValueError(f"expense outside report range: {expense.month_key}")
        grouped[expense.month_key][expense.category] += expense.amount
    return {month: dict(categories) for month, categories in grouped.items()}


sample_expenses = [
    Expense(date(2026, 1, 5), "groceries", Decimal("42.10")),
    Expense(date(2026, 1, 12), "transportation", Decimal("18.00")),
    Expense(date(2026, 3, 2), "groceries", Decimal("50.00")),
]

summary = summarize_by_month_and_category(sample_expenses, "2026-01", "2026-03")
print(summary["2026-02"])
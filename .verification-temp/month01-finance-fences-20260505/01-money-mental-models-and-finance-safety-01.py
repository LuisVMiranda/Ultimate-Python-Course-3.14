from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class BudgetEntry:
    label: str
    kind: str
    category: str
    amount: Decimal


def summarize_entries(entries: list[BudgetEntry]) -> dict[str, Decimal]:
    income = sum((entry.amount for entry in entries if entry.kind == "income"), Decimal("0.00"))
    expenses = sum((entry.amount for entry in entries if entry.kind == "expense"), Decimal("0.00"))
    return {
        "income": income,
        "expenses": expenses,
        "remaining": income - expenses,
    }


if __name__ == "__main__":
    fictional_entries = [
        BudgetEntry("monthly paycheck", "income", "income", Decimal("3200.00")),
        BudgetEntry("rent", "expense", "housing", Decimal("1200.00")),
        BudgetEntry("groceries", "expense", "food", Decimal("410.25")),
    ]
    print(summarize_entries(fictional_entries))
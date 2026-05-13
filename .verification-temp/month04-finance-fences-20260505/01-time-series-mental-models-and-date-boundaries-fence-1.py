from __future__ import annotations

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


def parse_expense(spent_on: str, category: str, amount: str) -> Expense:
    clean_category = category.strip().casefold()
    if not clean_category:
        raise ValueError("category is required")
    parsed_amount = Decimal(amount).quantize(Decimal("0.01"))
    if parsed_amount < Decimal("0.00"):
        raise ValueError("expense amount must be zero or greater")
    return Expense(
        spent_on=date.fromisoformat(spent_on.strip()),
        category=clean_category,
        amount=parsed_amount,
    )


sample = parse_expense("2026-03-15", " Groceries ", "84.30")
print(sample.month_key, sample.category, sample.amount)
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


ALLOWED_KINDS = {"income", "expense"}
ALLOWED_CATEGORIES = {"income", "housing", "food", "transportation", "savings", "utilities", "other"}


@dataclass(frozen=True)
class BudgetLine:
    label: str
    kind: str
    category: str
    amount: Decimal


def validate_budget_line(line: BudgetLine) -> list[str]:
    issues: list[str] = []
    if not line.label.strip():
        issues.append("label is required")
    if line.kind not in ALLOWED_KINDS:
        issues.append("kind must be income or expense")
    if line.category not in ALLOWED_CATEGORIES:
        issues.append("category is not supported")
    if line.amount < Decimal("0.00"):
        issues.append("amount cannot be negative in this beginner budget model")
    if line.kind == "income" and line.category != "income":
        issues.append("income lines must use the income category")
    return issues


def category_totals(lines: list[BudgetLine]) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for line in lines:
        if validate_budget_line(line):
            continue
        if line.kind == "expense":
            totals[line.category] = totals.get(line.category, Decimal("0.00")) + line.amount
    return totals


if __name__ == "__main__":
    lines = [
        BudgetLine("paycheck", "income", "income", Decimal("3200.00")),
        BudgetLine("rent", "expense", "housing", Decimal("1200.00")),
        BudgetLine("bus pass", "expense", "transportation", Decimal("80.00")),
    ]
    print(category_totals(lines))
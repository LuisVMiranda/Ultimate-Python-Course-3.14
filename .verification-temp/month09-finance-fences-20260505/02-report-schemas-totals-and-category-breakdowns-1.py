from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date
from decimal import Decimal, InvalidOperation
from json import dumps


CENT = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    posted_on: date
    category: str
    amount: Decimal


@dataclass(frozen=True)
class MonthlyReport:
    period: str
    currency: str
    income: str
    expenses: str
    net_flow: str
    category_expenses: dict[str, str]
    record_count: int


def money(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(CENT)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount: {raw!r}") from exc


def transaction_from_row(row: dict[str, str]) -> Transaction:
    category = row["category"].strip().title()
    if not category:
        raise ValueError("Category is required.")
    return Transaction(
        posted_on=date.fromisoformat(row["posted_on"]),
        category=category,
        amount=money(row["amount"]),
    )


def format_money(value: Decimal) -> str:
    return str(value.quantize(CENT))


def build_report(rows: list[dict[str, str]], year: int, month: int, currency: str) -> MonthlyReport:
    income = Decimal("0.00")
    expenses = Decimal("0.00")
    category_expenses: dict[str, Decimal] = {}
    record_count = 0

    for row in rows:
        transaction = transaction_from_row(row)
        if (transaction.posted_on.year, transaction.posted_on.month) != (year, month):
            continue
        record_count += 1
        if transaction.amount >= 0:
            income += transaction.amount
        else:
            expense = abs(transaction.amount)
            expenses += expense
            category_expenses[transaction.category] = category_expenses.get(transaction.category, Decimal("0.00")) + expense

    formatted_categories = {
        category: format_money(total)
        for category, total in sorted(category_expenses.items())
    }
    return MonthlyReport(
        period=f"{year:04d}-{month:02d}",
        currency=currency.upper(),
        income=format_money(income),
        expenses=format_money(expenses),
        net_flow=format_money(income - expenses),
        category_expenses=formatted_categories,
        record_count=record_count,
    )


fictional_rows = [
    {"posted_on": "2026-04-01", "category": "salary", "amount": "3200.00"},
    {"posted_on": "2026-04-02", "category": "rent", "amount": "-1250.00"},
    {"posted_on": "2026-04-03", "category": "groceries", "amount": "-92.10"},
    {"posted_on": "2026-04-04", "category": "groceries", "amount": "-37.25"},
]

report = build_report(fictional_rows, 2026, 4, "usd")
print(dumps(asdict(report), indent=2, sort_keys=True))

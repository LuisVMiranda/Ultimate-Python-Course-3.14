from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Transaction:
    posted_on: date
    category: str
    amount: Decimal


def parse_money(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise ValueError(f"Invalid money value: {raw!r}") from exc


def parse_transaction(row: dict[str, str]) -> Transaction:
    return Transaction(
        posted_on=date.fromisoformat(row["posted_on"]),
        category=row["category"].strip().title(),
        amount=parse_money(row["amount"]),
    )


def is_in_month(transaction: Transaction, year: int, month: int) -> bool:
    return transaction.posted_on.year == year and transaction.posted_on.month == month


def summarize_month(rows: list[dict[str, str]], year: int, month: int) -> dict[str, Decimal]:
    income = Decimal("0.00")
    expenses = Decimal("0.00")

    for row in rows:
        transaction = parse_transaction(row)
        if not is_in_month(transaction, year, month):
            continue
        if transaction.amount >= 0:
            income += transaction.amount
        else:
            expenses += abs(transaction.amount)

    return {
        "income": income.quantize(Decimal("0.01")),
        "expenses": expenses.quantize(Decimal("0.01")),
        "net": (income - expenses).quantize(Decimal("0.01")),
    }


fictional_rows = [
    {"posted_on": "2026-04-01", "category": "salary", "amount": "3200.00"},
    {"posted_on": "2026-04-03", "category": "rent", "amount": "-1250.00"},
    {"posted_on": "2026-04-08", "category": "groceries", "amount": "-182.45"},
    {"posted_on": "2026-05-01", "category": "salary", "amount": "3200.00"},
]

summary = summarize_month(fictional_rows, 2026, 4)
print(summary)

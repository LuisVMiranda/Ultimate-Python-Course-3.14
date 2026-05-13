from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from collections import defaultdict

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    category: str
    amount: Decimal


def summarize_by_category(transactions: list[Transaction]) -> dict[str, Decimal]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    for item in transactions:
        totals[item.category] += item.amount
    return {key: value.quantize(MONEY_PLACES) for key, value in sorted(totals.items())}


def running_balances(transactions: list[Transaction]) -> list[tuple[str, Decimal]]:
    balance = Decimal("0.00")
    rows: list[tuple[str, Decimal]] = []
    ordered = sorted(transactions, key=lambda item: (item.posted_on, item.transaction_id))

    for item in ordered:
        balance += item.amount
        rows.append((item.transaction_id, balance.quantize(MONEY_PLACES)))

    return rows


sample = [
    Transaction("tx-002", date.fromisoformat("2026-05-02"), "food", Decimal("-21.35")),
    Transaction("tx-001", date.fromisoformat("2026-05-01"), "income", Decimal("400.00")),
    Transaction("tx-003", date.fromisoformat("2026-05-03"), "transport", Decimal("-12.00")),
]

print(summarize_by_category(sample))
print(running_balances(sample))

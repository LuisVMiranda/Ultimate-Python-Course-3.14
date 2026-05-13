from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


@dataclass(frozen=True)
class DailyFeatures:
    account_id: str
    occurred_on: date
    transaction_count: int
    total_amount: Decimal
    largest_amount: Decimal
    merchants: tuple[str, ...]
    channels: tuple[str, ...]


def normalize_label(raw: str) -> str:
    return " ".join(raw.strip().split()).upper()


def build_daily_features(transactions: list[Transaction]) -> list[DailyFeatures]:
    grouped: dict[tuple[str, date], list[Transaction]] = defaultdict(list)
    for transaction in transactions:
        grouped[(transaction.account_id, transaction.occurred_on)].append(transaction)

    summaries: list[DailyFeatures] = []
    for (account_id, occurred_on), rows in sorted(grouped.items()):
        amounts = [row.amount for row in rows]
        merchants = tuple(sorted({normalize_label(row.merchant) for row in rows}))
        channels = tuple(sorted({row.channel.lower() for row in rows}))
        summaries.append(
            DailyFeatures(
                account_id=account_id,
                occurred_on=occurred_on,
                transaction_count=len(rows),
                total_amount=sum(amounts, Decimal("0.00")),
                largest_amount=max(amounts),
                merchants=merchants,
                channels=channels,
            )
        )
    return summaries


transactions = [
    Transaction("TXN-0001", "ACCT-1", date(2026, 5, 5), "Fictional Cafe", Decimal("18.25"), "card"),
    Transaction("TXN-0002", "ACCT-1", date(2026, 5, 5), "fictional   cafe", Decimal("21.10"), "card"),
    Transaction("TXN-0003", "ACCT-1", date(2026, 5, 5), "Fictional Electronics", Decimal("720.00"), "online"),
    Transaction("TXN-0004", "ACCT-2", date(2026, 5, 5), "Fictional Market", Decimal("44.50"), "card"),
]

for summary in build_daily_features(transactions):
    print(summary)

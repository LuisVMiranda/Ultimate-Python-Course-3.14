from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

HIGH_AMOUNT_THRESHOLD = Decimal("750.00")
DAILY_COUNT_THRESHOLD = 4
DAILY_TOTAL_THRESHOLD = Decimal("1200.00")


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


@dataclass(frozen=True)
class ReviewFlag:
    subject_id: str
    account_id: str
    reason_code: str
    severity: str
    explanation: str


def high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="HIGH_AMOUNT_REVIEW",
        severity="medium",
        explanation=f"Amount {transaction.amount} is at or above {HIGH_AMOUNT_THRESHOLD}.",
    )


def online_high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.channel != "online" or transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="ONLINE_HIGH_AMOUNT_REVIEW",
        severity="high",
        explanation="Online transaction also meets the high-amount review threshold.",
    )


def daily_velocity_rule(features: DailyFeatures) -> ReviewFlag | None:
    if features.transaction_count < DAILY_COUNT_THRESHOLD and features.total_amount < DAILY_TOTAL_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=f"{features.account_id}:{features.occurred_on.isoformat()}",
        account_id=features.account_id,
        reason_code="DAILY_VELOCITY_REVIEW",
        severity="medium",
        explanation=(
            f"{features.transaction_count} transactions totaling {features.total_amount} "
            f"on {features.occurred_on.isoformat()}."
        ),
    )


def run_transaction_rules(transactions: list[Transaction]) -> list[ReviewFlag]:
    rules = [high_amount_rule, online_high_amount_rule]
    flags: list[ReviewFlag] = []
    for transaction in transactions:
        for rule in rules:
            flag = rule(transaction)
            if flag is not None:
                flags.append(flag)
    return flags


transactions = [
    Transaction("TXN-0001", "ACCT-1", date(2026, 5, 5), "Fictional Cafe", Decimal("18.25"), "card"),
    Transaction("TXN-0002", "ACCT-1", date(2026, 5, 5), "Fictional Electronics", Decimal("845.00"), "online"),
]
features = DailyFeatures(
    "ACCT-1",
    date(2026, 5, 5),
    transaction_count=5,
    total_amount=Decimal("1300.00"),
    largest_amount=Decimal("845.00"),
    merchants=("FICTIONAL CAFE", "FICTIONAL ELECTRONICS"),
    channels=("card", "online"),
)

for flag in [*run_transaction_rules(transactions), daily_velocity_rule(features)]:
    if flag is not None:
        print(flag)

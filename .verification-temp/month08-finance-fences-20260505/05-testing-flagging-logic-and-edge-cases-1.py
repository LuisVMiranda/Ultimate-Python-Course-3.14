from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import unittest

HIGH_AMOUNT_THRESHOLD = Decimal("750.00")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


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


def mask_identifier(identifier: str, visible: int = 4) -> str:
    clean = identifier.strip().upper()
    if len(clean) <= visible:
        return "*" * len(clean)
    return f"{'*' * (len(clean) - visible)}{clean[-visible:]}"


class SuspiciousFlagTests(unittest.TestCase):
    def make_transaction(self, amount: str) -> Transaction:
        return Transaction(
            transaction_id="TXN-0001",
            account_id="ACCT-DEMO-99",
            occurred_on=date(2026, 5, 5),
            merchant="Fictional Shop",
            amount=Decimal(amount),
            channel="card",
        )

    def test_amount_below_threshold_is_not_flagged(self) -> None:
        self.assertIsNone(high_amount_rule(self.make_transaction("749.99")))

    def test_amount_at_threshold_is_flagged_with_reason_code(self) -> None:
        flag = high_amount_rule(self.make_transaction("750.00"))

        self.assertIsNotNone(flag)
        assert flag is not None
        self.assertEqual(flag.reason_code, "HIGH_AMOUNT_REVIEW")
        self.assertEqual(flag.severity, "medium")

    def test_identifier_masking_keeps_only_suffix(self) -> None:
        self.assertEqual(mask_identifier("ACCT-DEMO-99"), "********O-99")

    def test_short_identifier_is_fully_masked(self) -> None:
        self.assertEqual(mask_identifier("AB"), "**")


if __name__ == "__main__":
    unittest.main()

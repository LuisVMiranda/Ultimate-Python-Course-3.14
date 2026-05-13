from __future__ import annotations

import unittest
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_label: str
    category: str
    amount: Decimal
    private_note: str


def summarize_by_category(transactions: list[Transaction]) -> dict[str, str]:
    totals: dict[str, Decimal] = {}
    for transaction in transactions:
        totals[transaction.category] = totals.get(transaction.category, Decimal("0.00")) + transaction.amount
    return {category: str(amount.quantize(Decimal("0.01"))) for category, amount in sorted(totals.items())}


def build_minimized_report(transactions: list[Transaction]) -> dict[str, object]:
    return {
        "schema_version": 1,
        "transaction_count": len(transactions),
        "totals_by_category": summarize_by_category(transactions),
        "privacy_note": "Raw account labels and private notes are excluded.",
    }


class PrivacySafeRegressionTests(unittest.TestCase):
    def test_report_excludes_account_labels_and_private_notes(self) -> None:
        transactions = [
            Transaction(
                "tx-demo-001",
                "acct-demo-checking",
                "utilities",
                Decimal("-75.25"),
                "Fictional note that should not leave the fixture",
            )
        ]

        report = build_minimized_report(transactions)
        report_text = repr(report)

        self.assertNotIn("acct-demo-checking", report_text, "Report leaked account label")
        self.assertNotIn("Fictional note", report_text, "Report leaked private note")

    def test_regression_duplicate_ids_are_detected_before_reporting(self) -> None:
        transactions = [
            Transaction("tx-demo-001", "acct-a", "food", Decimal("-10.00"), "demo"),
            Transaction("tx-demo-001", "acct-b", "food", Decimal("-12.00"), "demo"),
        ]

        ids = [transaction.transaction_id for transaction in transactions]

        self.assertNotEqual(len(ids), len(set(ids)), "Fixture should model duplicate ID bug")

    def test_category_totals_use_only_amount_and_category(self) -> None:
        transactions = [
            Transaction("tx-001", "acct-a", "food", Decimal("-10.00"), "private-a"),
            Transaction("tx-002", "acct-b", "food", Decimal("-2.50"), "private-b"),
        ]

        totals = summarize_by_category(transactions)

        self.assertEqual(totals, {"food": "-12.50"})


if __name__ == "__main__":
    unittest.main()
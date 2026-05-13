from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from collections import defaultdict
import unittest

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    category: str
    amount: Decimal
    private_note: str = ""


def category_report(transactions: list[Transaction]) -> list[dict[str, str]]:
    totals: defaultdict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    counts: defaultdict[str, int] = defaultdict(int)

    for item in transactions:
        totals[item.category] += item.amount
        counts[item.category] += 1

    return [
        {
            "category": category,
            "transaction_count": str(counts[category]),
            "total": str(totals[category].quantize(MONEY_PLACES)),
        }
        for category in sorted(totals)
    ]


class LedgerReportTests(unittest.TestCase):
    def test_report_omits_private_notes_and_calculates_totals(self) -> None:
        ledger = [
            Transaction("tx-001", date.fromisoformat("2026-05-01"), "income", Decimal("500.00"), "client name"),
            Transaction("tx-002", date.fromisoformat("2026-05-02"), "food", Decimal("-25.10"), "favorite store"),
            Transaction("tx-003", date.fromisoformat("2026-05-03"), "food", Decimal("-14.90"), "receipt note"),
        ]

        report = category_report(ledger)

        self.assertEqual(
            report,
            [
                {"category": "food", "transaction_count": "2", "total": "-40.00"},
                {"category": "income", "transaction_count": "1", "total": "500.00"},
            ],
        )
        self.assertNotIn("private_note", report[0])


if __name__ == "__main__":
    unittest.main()

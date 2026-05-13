from __future__ import annotations

from decimal import Decimal
import json
import unittest


def build_budget_report(income: Decimal, expenses: Decimal, categories: dict[str, Decimal]) -> dict[str, object]:
    remaining = income - expenses
    return {
        "profile": "fictional-budget",
        "income": str(income),
        "expenses": str(expenses),
        "remaining": str(remaining),
        "category_totals": {name: str(amount) for name, amount in sorted(categories.items())},
        "privacy_note": "Report excludes names, account numbers, and raw transaction notes.",
    }


def report_to_json(report: dict[str, object]) -> str:
    return json.dumps(report, indent=2, sort_keys=True)


class BudgetReportTests(unittest.TestCase):
    def test_report_uses_string_amounts(self) -> None:
        report = build_budget_report(
            Decimal("3200.00"),
            Decimal("1690.25"),
            {"housing": Decimal("1200.00"), "food": Decimal("410.25"), "transportation": Decimal("80.00")},
        )
        self.assertEqual(report["remaining"], "1509.75")
        self.assertEqual(report["category_totals"]["food"], "410.25")

    def test_report_json_has_privacy_note(self) -> None:
        report = build_budget_report(Decimal("100.00"), Decimal("25.00"), {"food": Decimal("25.00")})
        encoded = report_to_json(report)
        self.assertIn("privacy_note", encoded)
        self.assertNotIn("account_number", encoded)


if __name__ == "__main__":
    unittest.main()
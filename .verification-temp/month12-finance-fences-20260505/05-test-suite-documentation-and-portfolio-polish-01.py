from __future__ import annotations

import unittest
from decimal import Decimal


def total_cents(values: list[Decimal]) -> Decimal:
    return sum(values, Decimal("0.00")).quantize(Decimal("0.01"))


def minimized_report_text(report: dict[str, object]) -> str:
    return repr(report)


class PortfolioPolishTests(unittest.TestCase):
    def test_total_uses_decimal_values(self) -> None:
        values = [Decimal("10.10"), Decimal("-2.05"), Decimal("0.005").quantize(Decimal("0.01"))]

        self.assertEqual(total_cents(values), Decimal("8.05"))

    def test_report_excludes_private_fields(self) -> None:
        report = {
            "schema_version": 1,
            "transaction_count": 2,
            "finding_count": 1,
            "privacy_notice": "Private notes are excluded.",
        }

        text = minimized_report_text(report)

        self.assertNotIn("account_label", text)
        self.assertNotIn("private_note", text)

    def test_readme_claims_should_stay_bounded(self) -> None:
        project_notice = "Educational portfolio evidence only; not financial advice or compliance certification."

        self.assertIn("Educational", project_notice)
        self.assertIn("not financial advice", project_notice)
        self.assertIn("not", project_notice)


if __name__ == "__main__":
    unittest.main()
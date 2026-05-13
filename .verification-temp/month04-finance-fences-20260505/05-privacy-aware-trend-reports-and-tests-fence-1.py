from __future__ import annotations

from decimal import Decimal
import json
import unittest


def decimal_to_text(value: Decimal) -> str:
    return str(value.quantize(Decimal("0.01")))


def build_report(
    monthly_categories: dict[str, dict[str, Decimal]],
    trend_signals: dict[str, str],
) -> dict[str, object]:
    return {
        "metadata": {
            "purpose": "educational fictional expense trend report",
            "privacy_note": "raw transaction descriptions are excluded",
        },
        "months": [
            {
                "month": month,
                "categories": {
                    category: decimal_to_text(total)
                    for category, total in sorted(categories.items())
                },
                "trend_signal": trend_signals.get(month, "not calculated"),
            }
            for month, categories in sorted(monthly_categories.items())
        ],
    }


class TrendReportTests(unittest.TestCase):
    def test_report_excludes_raw_descriptions(self) -> None:
        report = build_report(
            {"2026-01": {"groceries": Decimal("150.00")}},
            {"2026-01": "not enough history"},
        )

        encoded = json.dumps(report)

        self.assertIn("groceries", encoded)
        self.assertIn("raw transaction descriptions are excluded", encoded)
        self.assertNotIn("private pharmacy note", encoded)

    def test_report_formats_decimal_totals_as_text(self) -> None:
        report = build_report(
            {"2026-01": {"transportation": Decimal("42.5")}},
            {"2026-01": "not enough history"},
        )

        first_month = report["months"][0]

        self.assertEqual(first_month["categories"]["transportation"], "42.50")


if __name__ == "__main__":
    unittest.main()
from __future__ import annotations

from decimal import Decimal
import unittest


def mask_owner(owner: str) -> str:
    clean = owner.strip()
    if len(clean) < 2:
        return "redacted"
    return f"{clean[0]}***{clean[-1]}"


def build_minimized_report(
    owner: str,
    total_value: Decimal,
    allocation_rows: list[dict[str, str]],
    risk_summary: dict[str, str],
) -> dict[str, object]:
    public_rows = []
    for row in allocation_rows:
        public_rows.append(
            {
                "symbol": row["symbol"],
                "asset_class": row["asset_class"],
                "market_value": row["market_value"],
                "weight_percent": row["weight_percent"],
            }
        )
    return {
        "metadata": {
            "owner": mask_owner(owner),
            "purpose": "educational fictional portfolio summary",
            "limitations": "not investment, tax, banking, or financial advice",
        },
        "portfolio": {
            "total_value": str(total_value.quantize(Decimal("0.01"))),
            "allocations": public_rows,
        },
        "risk": risk_summary,
    }


class PortfolioReportTests(unittest.TestCase):
    def test_report_masks_owner_and_keeps_public_fields(self) -> None:
        report = build_minimized_report(
            "Riley Stone",
            Decimal("1000.00"),
            [
                {
                    "symbol": "PYBK",
                    "asset_class": "Stock",
                    "market_value": "600.00",
                    "weight_percent": "60.00",
                    "private_note": "do not expose",
                }
            ],
            {"maximum_drawdown_percent": "5.00", "limitations": "historical signal only"},
        )

        self.assertEqual(report["metadata"]["owner"], "R***e")
        self.assertNotIn("private_note", report["portfolio"]["allocations"][0])
        self.assertIn("not investment", report["metadata"]["limitations"])

    def test_short_owner_is_redacted(self) -> None:
        report = build_minimized_report("A", Decimal("10"), [], {"limitations": "historical signal only"})
        self.assertEqual(report["metadata"]["owner"], "redacted")


if __name__ == "__main__":
    unittest.main()

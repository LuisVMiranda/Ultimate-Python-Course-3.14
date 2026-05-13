from __future__ import annotations

import json
import unittest
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal, InvalidOperation


CENT = Decimal("0.01")


@dataclass(frozen=True)
class Report:
    period: str
    income: str
    expenses: str
    net_flow: str
    record_count: int


def parse_amount(raw: str) -> Decimal:
    try:
        return Decimal(raw).quantize(CENT)
    except InvalidOperation as exc:
        raise ValueError(f"Invalid amount: {raw!r}") from exc


def build_report(rows: list[dict[str, str]], year: int, month: int) -> Report:
    income = Decimal("0.00")
    expenses = Decimal("0.00")
    count = 0
    for row in rows:
        posted_on = date.fromisoformat(row["posted_on"])
        if (posted_on.year, posted_on.month) != (year, month):
            continue
        amount = parse_amount(row["amount"])
        count += 1
        if amount >= 0:
            income += amount
        else:
            expenses += abs(amount)

    return Report(
        period=f"{year:04d}-{month:02d}",
        income=str(income.quantize(CENT)),
        expenses=str(expenses.quantize(CENT)),
        net_flow=str((income - expenses).quantize(CENT)),
        record_count=count,
    )


def to_minimized_json(report: Report) -> str:
    return json.dumps(asdict(report), sort_keys=True)


class MonthlyReportTests(unittest.TestCase):
    def test_report_totals_include_only_requested_month(self) -> None:
        rows = [
            {"posted_on": "2026-04-01", "amount": "3200.00", "memo": "Private payroll note"},
            {"posted_on": "2026-04-02", "amount": "-1200.00", "memo": "Private rent note"},
            {"posted_on": "2026-05-01", "amount": "-999.00", "memo": "Wrong month"},
        ]

        report = build_report(rows, 2026, 4)

        self.assertEqual(report.income, "3200.00")
        self.assertEqual(report.expenses, "1200.00")
        self.assertEqual(report.net_flow, "2000.00")
        self.assertEqual(report.record_count, 2)

    def test_json_output_does_not_include_private_memo(self) -> None:
        rows = [{"posted_on": "2026-04-01", "amount": "10.00", "memo": "Do not export"}]

        output = to_minimized_json(build_report(rows, 2026, 4))

        self.assertNotIn("Do not export", output)
        self.assertIn('"period": "2026-04"', output)

    def test_invalid_amount_fails_before_report_is_trusted(self) -> None:
        rows = [{"posted_on": "2026-04-01", "amount": "not-money"}]

        with self.assertRaises(ValueError):
            build_report(rows, 2026, 4)


if __name__ == "__main__":
    unittest.main()

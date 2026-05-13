from __future__ import annotations

import unittest
from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {"date", "channel", "visits", "signups", "revenue"}


@dataclass(frozen=True)
class Metric:
    key: str
    label: str
    value: float
    display: str
    status: str


def prepare_dashboard_data(frame: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing dashboard columns: {sorted(missing)}")

    clean = frame.copy()
    clean["date"] = pd.to_datetime(clean["date"], errors="coerce")
    for column in ["visits", "signups", "revenue"]:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")

    if clean[["date", "visits", "signups", "revenue"]].isna().any().any():
        raise ValueError("Dashboard input has unparseable dates or numeric values.")
    if (clean["visits"] < 0).any() or (clean["signups"] < 0).any() or (clean["revenue"] < 0).any():
        raise ValueError("Dashboard counts and revenue cannot be negative.")
    if (clean["signups"] > clean["visits"]).any():
        raise ValueError("Signups cannot be greater than visits.")

    return clean


def calculate_metrics(frame: pd.DataFrame) -> list[Metric]:
    clean = prepare_dashboard_data(frame)
    visits = float(clean["visits"].sum())
    signups = float(clean["signups"].sum())
    revenue = float(clean["revenue"].sum())
    conversion_rate = signups / visits if visits else 0.0

    return [
        Metric("visits", "Total visits", visits, f"{visits:,.0f}", "ok"),
        Metric("conversion", "Signup conversion", conversion_rate, f"{conversion_rate:.1%}", "watch" if conversion_rate < 0.08 else "ok"),
        Metric("revenue", "Revenue", revenue, f"${revenue:,.2f}", "watch" if revenue < 10_000 else "ok"),
    ]


class MetricModelTests(unittest.TestCase):
    def test_metric_values_are_calculated_from_clean_input(self) -> None:
        frame = pd.DataFrame(
            [
                {"date": "2026-04-01", "channel": "Search", "visits": 1000, "signups": 100, "revenue": 9000},
                {"date": "2026-04-02", "channel": "Email", "visits": 500, "signups": 50, "revenue": 3000},
            ]
        )
        metrics = {metric.key: metric for metric in calculate_metrics(frame)}
        self.assertEqual("1,500", metrics["visits"].display)
        self.assertEqual("10.0%", metrics["conversion"].display)
        self.assertEqual("$12,000.00", metrics["revenue"].display)

    def test_impossible_conversion_fails(self) -> None:
        frame = pd.DataFrame(
            [{"date": "2026-04-01", "channel": "Search", "visits": 10, "signups": 12, "revenue": 100}]
        )
        with self.assertRaisesRegex(ValueError, "Signups cannot"):
            calculate_metrics(frame)


if __name__ == "__main__":
    unittest.main()
# Dashboard Data Contracts And Metric Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a data contract for a dashboard input file.
- Convert raw rows into typed metric inputs.
- Create reusable metric definitions.
- Test dashboard calculations against expected values.
- Explain why dashboards should fail loudly when required data is missing.

## 🧠 Layman Explanation

A dashboard data contract is like a delivery checklist. If a restaurant orders flour, tomatoes, and cheese, the kitchen should not pretend dinner is ready when only tomatoes arrive. A dashboard should not pretend the business is healthy when required columns, dates, or numeric fields are missing.

> Key mental model: a dashboard contract says what must be true before numbers are allowed on screen.

## 🌍 Why This Matters

Dashboards are often refreshed repeatedly. A small upstream change can silently break a metric: a renamed column, a new status value, a date parsed as text, or a percentage calculated from a smaller denominator. Professional dashboards protect readers by checking the input shape before rendering attractive output.

This lesson uses a simple metric model so calculation, status, and explanation stay consistent across the dashboard.

## 📚 Concept Walkthrough

| Contract Area | Example Rule | Dashboard Risk |
|---|---|---|
| Required columns | `date`, `channel`, `visits`, `signups`, `revenue` | Missing metric inputs |
| Type conversion | `visits` must be numeric | Bad percentages |
| Domain rules | `signups <= visits` | Impossible conversion rates |
| Date rules | dates must parse | Broken trends |
| Metric model | `name`, `value`, `status`, `detail` | Inconsistent cards |

Contract checks should happen before rendering. If the contract fails, the dashboard should produce a clear error for the builder instead of a misleading page for the audience.

## 💻 Code Example

```python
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
```

The tests are not decoration. They protect the dashboard's meaning when input data changes.

## ⚠️ Common Mistakes

- Rendering a dashboard even after required columns are missing.
- Converting bad numeric values to zero without warning.
- Calculating rates without checking the denominator.
- Mixing metric calculation and HTML formatting in one large function.
- Testing only the happy path.

## 💡 Reminder

The prettier the dashboard, the more important it is to prove the numbers are allowed to appear.

## 🧼 Clean-Code Lens

- Put required columns in one named constant.
- Return a clean DataFrame from a preparation function.
- Use dataclasses to keep metric fields consistent.
- Test invalid input, not just expected output.
- Raise specific errors that help the dashboard builder fix the source.

## 🧪 Practice Tasks

1. Add a `refunds` column and validate that refunds cannot exceed revenue.
2. Add an average revenue per signup metric.
3. Write a test for a missing `date` column.
4. Add a status of `danger` when conversion falls below 5%.
5. Document the data contract in a short Markdown table.

## ✅ Knowledge Check

1. What problem does a dashboard data contract solve?
2. Why should bad numeric values raise an error instead of becoming zero?
3. Why does `signups <= visits` matter?
4. What does a metric dataclass make easier?
5. Why should tests cover invalid dashboard input?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: repeatable refresh, silent drift, impossible rates, consistent metric shape, failure-path tests
  WATCH: zero-filled bad data can look valid
END

PRACTICE
BEGIN
  ADD: refunds rule, average revenue metric, missing-column test
  UPDATE: status thresholds, contract table
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas API reference: pandas.to_numeric](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.to_numeric.html)
- [pandas API reference: pandas.to_datetime](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.to_datetime.html)

## 🧭 Takeaways

- Dashboard contracts protect readers from silent upstream changes.
- Metric models keep cards, tests, and JSON evidence aligned.
- A dashboard builder should fail clearly before it publishes impossible numbers.

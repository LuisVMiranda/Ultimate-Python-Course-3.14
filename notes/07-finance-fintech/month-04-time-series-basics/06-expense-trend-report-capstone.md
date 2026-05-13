# 06 - Expense Trend Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local expense trend report CLI with `argparse`.
- Read fictional expense CSV files with safe validation.
- Group expenses by month and category.
- Compute simple moving-average trend signals.
- Write a minimized JSON report and test the capstone.

## 🧠 Layman Explanation

This capstone is a small reporting desk. It receives fictional expense rows, checks the dates and amounts, places each row into the right monthly bucket, calculates simple trend observations, and writes a report that avoids private transaction details.

> Key mental model: an expense trend report should explain what changed, not tell someone what financial choice to make.

The tool is educational. It does not connect to banks, fetch live market data, process real account credentials, give investment advice, give tax advice, or replace regulated financial software.

## 🌍 Why This Matters

The capstone combines job-ready habits from the first four Finance and Fintech months: exact money handling, CSV validation, clear period logic, privacy-aware reporting, tests, and honest limitations.

| Capstone Part | Professional Habit |
|---|---|
| CSV import | Require headers and row-level validation |
| Date handling | Use explicit monthly periods |
| `Decimal` money | Avoid binary floating-point cents errors |
| Trend signals | Describe observations without advice |
| JSON report | Share minimized structured output |
| Tests | Prove behavior on deterministic fictional fixtures |

## 📚 Concept Walkthrough

The project has five small responsibilities:

| Responsibility | Function |
|---|---|
| Parse rows | Convert CSV text into `Expense` objects |
| Build periods | Create a complete month range |
| Summarize | Group category totals and monthly totals |
| Signal | Compare totals with a moving-average window |
| Report | Write JSON without raw descriptions |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import StringIO
import json
from pathlib import Path
import shutil
import unittest

MONEY_PLACES = Decimal("0.01")
REQUIRED_COLUMNS = {"spent_on", "category", "amount", "description"}


@dataclass(frozen=True)
class Expense:
    spent_on: date
    category: str
    amount: Decimal

    @property
    def month_key(self) -> str:
        return f"{self.spent_on.year:04d}-{self.spent_on.month:02d}"


def parse_money(raw: str) -> Decimal:
    value = raw.strip()
    if "$" in value or "," in value:
        raise ValueError("amount must be plain decimal text")
    try:
        amount = Decimal(value).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid amount: {raw!r}") from exc
    if amount < Decimal("0.00"):
        raise ValueError("expense amount must be zero or greater")
    return amount


def read_expenses(csv_text: str) -> list[Expense]:
    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("CSV must include headers")
    missing = REQUIRED_COLUMNS.difference(reader.fieldnames)
    if missing:
        raise ValueError(f"missing columns: {', '.join(sorted(missing))}")

    expenses: list[Expense] = []
    for line_number, row in enumerate(reader, start=2):
        try:
            category = row["category"].strip().casefold()
            if not category:
                raise ValueError("category is required")
            expenses.append(
                Expense(
                    spent_on=date.fromisoformat(row["spent_on"].strip()),
                    category=category,
                    amount=parse_money(row["amount"]),
                )
            )
        except ValueError as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc
    return expenses


def month_range(start_month: str, end_month: str) -> list[str]:
    start_year, start_value = [int(part) for part in start_month.split("-")]
    end_year, end_value = [int(part) for part in end_month.split("-")]
    if (start_year, start_value) > (end_year, end_value):
        raise ValueError("start month must be before or equal to end month")

    months: list[str] = []
    year, month = start_year, start_value
    while (year, month) <= (end_year, end_value):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year += 1
            month = 1
    return months


def summarize_expenses(
    expenses: list[Expense],
    start_month: str,
    end_month: str,
) -> tuple[dict[str, dict[str, Decimal]], dict[str, Decimal]]:
    categories: dict[str, dict[str, Decimal]] = {
        month: defaultdict(lambda: Decimal("0.00")) for month in month_range(start_month, end_month)
    }
    totals = {month: Decimal("0.00") for month in categories}

    for expense in expenses:
        if expense.month_key not in categories:
            raise ValueError(f"expense outside report range: {expense.month_key}")
        categories[expense.month_key][expense.category] += expense.amount
        totals[expense.month_key] += expense.amount

    return {month: dict(values) for month, values in categories.items()}, totals


def trend_signals(monthly_totals: dict[str, Decimal], window: int = 3) -> dict[str, str]:
    if window < 2:
        raise ValueError("window must be at least 2")
    signals: dict[str, str] = {}
    months = sorted(monthly_totals)
    for index, month in enumerate(months):
        if index + 1 < window:
            signals[month] = "not enough history"
            continue
        window_months = months[index + 1 - window : index + 1]
        window_total = sum((monthly_totals[item] for item in window_months), Decimal("0.00"))
        average = (window_total / Decimal(window)).quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
        total = monthly_totals[month]
        if total > average:
            signals[month] = "above moving average"
        elif total < average:
            signals[month] = "below moving average"
        else:
            signals[month] = "matches moving average"
    return signals


def money_text(value: Decimal) -> str:
    return str(value.quantize(MONEY_PLACES))


def build_report(
    category_totals: dict[str, dict[str, Decimal]],
    monthly_totals: dict[str, Decimal],
    signals: dict[str, str],
) -> dict[str, object]:
    return {
        "metadata": {
            "purpose": "educational fictional expense trend report",
            "limitations": "observations only; not financial, tax, banking, or investment advice",
            "privacy_note": "raw descriptions and account-like details are excluded",
        },
        "months": [
            {
                "month": month,
                "total": money_text(monthly_totals[month]),
                "categories": {
                    category: money_text(total)
                    for category, total in sorted(category_totals[month].items())
                },
                "trend_signal": signals[month],
            }
            for month in sorted(monthly_totals)
        ],
    }


def write_report(input_path: Path, output_path: Path, start_month: str, end_month: str) -> dict[str, object]:
    if not input_path.exists():
        raise FileNotFoundError(f"missing input file: {input_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    expenses = read_expenses(input_path.read_text(encoding="utf-8"))
    category_totals, monthly_totals = summarize_expenses(expenses, start_month, end_month)
    report = build_report(category_totals, monthly_totals, trend_signals(monthly_totals))
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a fictional expense trend report.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--start-month", required=True)
    parser.add_argument("--end-month", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = write_report(args.input, args.output, args.start_month, args.end_month)
    print(f"wrote {len(report['months'])} monthly summaries to {args.output}")
    return 0


class ExpenseTrendReportTests(unittest.TestCase):
    def test_report_groups_months_and_excludes_descriptions(self) -> None:
        csv_text = (
            "spent_on,category,amount,description\n"
            "2026-01-03,Groceries,40.00,private grocery note\n"
            "2026-01-10,Transport,15.50,commute\n"
            "2026-03-05,Groceries,60.00,private pharmacy note\n"
        )

        expenses = read_expenses(csv_text)
        category_totals, monthly_totals = summarize_expenses(expenses, "2026-01", "2026-03")
        report = build_report(category_totals, monthly_totals, trend_signals(monthly_totals))
        encoded = json.dumps(report)

        self.assertEqual(report["months"][0]["total"], "55.50")
        self.assertEqual(report["months"][1]["total"], "0.00")
        self.assertIn("groceries", encoded)
        self.assertNotIn("private pharmacy note", encoded)

    def test_cli_writes_json_report(self) -> None:
        workspace = Path(".verification-temp") / "expense-trend-capstone-test"
        if workspace.exists():
            shutil.rmtree(workspace)
        workspace.mkdir(parents=True)
        input_path = workspace / "expenses.csv"
        output_path = workspace / "report.json"
        input_path.write_text(
            "spent_on,category,amount,description\n"
            "2026-01-01,Utilities,100.00,power bill\n"
            "2026-02-01,Utilities,120.00,power bill\n"
            "2026-03-01,Utilities,140.00,power bill\n",
            encoding="utf-8",
        )

        exit_code = main(
            [
                "--input",
                str(input_path),
                "--output",
                str(output_path),
                "--start-month",
                "2026-01",
                "--end-month",
                "2026-03",
            ]
        )
        saved = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(exit_code, 0)
        self.assertEqual(saved["months"][2]["trend_signal"], "above moving average")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Reading real financial files during practice | Privacy and trust risk | Use fictional fixtures |
| Leaving descriptions in JSON reports | May expose private context | Report categories and totals only |
| Treating trends as advice | Misleads the reader | State observations and limitations |
| Ignoring missing months | Hides gaps in evidence | Build a full month range |
| Skipping tests for the CLI | File behavior may break silently | Test with local deterministic fixtures |

## 💡 Reminder

The capstone should be boring in the best way: predictable inputs, clear validation, exact totals, minimized output, and tests that prove the important behavior.

## 🧼 Clean-Code Lens

- Keep parsing, summarizing, signaling, reporting, and CLI wiring separate.
- Validate headers and row values before grouping.
- Use `Decimal` for all money-like calculations.
- Write only minimized report data.
- Keep fixture files local, fictional, and deterministic.
- Use neutral language such as `above moving average`, not advice language.

## 🧪 Practice Tasks

1. Add a `--window` argument and validate that it is at least `2`.
2. Add a test for an expense outside the requested report range.
3. Add a `category_count` field to each monthly report.
4. Add a fixture with an empty February and confirm the report includes it.
5. Write a README paragraph explaining the capstone's privacy and no-advice limits.

## ✅ Knowledge Check

1. Why does the capstone require CSV headers?
2. Why does the report exclude raw descriptions?
3. What does the moving-average signal describe?
4. Why should missing months appear in the output?
5. Which tests prove the capstone is safe enough for fictional portfolio use?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: schema validation, privacy, moving-average observation
  WATCH: missing periods, deterministic CLI tests, no-advice limits
END

PRACTICE
BEGIN
  ADD: window argument, range test, category_count
  VERIFY: fictional fixtures, minimized JSON report
END
```

## 🔗 Resources

- [Official Python `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Official Python `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone turns time-series basics into a portfolio-ready local tool.
- Trend reports must protect privacy and avoid advice-like claims.
- Tests make date boundaries, missing months, and report output trustworthy.

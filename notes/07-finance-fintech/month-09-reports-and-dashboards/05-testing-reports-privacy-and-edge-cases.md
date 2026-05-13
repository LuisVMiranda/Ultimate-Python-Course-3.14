# Testing Reports, Privacy, and Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test monthly finance report calculations with deterministic fixtures.
- Check that private fields do not leak into report output.
- Cover edge cases such as blank months and invalid amounts.
- Use `unittest` to protect report behavior before building a CLI.

## 🧠 Layman Explanation

Testing a report is like checking the calculator before handing someone the summary. You do not need a giant dataset to start. A few carefully chosen fictional rows can prove whether the code handles normal months, empty months, invalid values, and private descriptions correctly.

> Key mental model: report tests should protect both the math and the information that should not appear.

For financial reports, privacy is part of correctness. A report that calculates totals correctly but leaks raw descriptions may still be a bad report.

## 🌍 Why This Matters

Reports often get copied, emailed, uploaded, or attached to tickets. That makes output minimization important.

| Test Area | Example Assertion | Why It Matters |
|---|---|---|
| Calculation | Income equals `3200.00` | Protects report math |
| Boundary | May rows excluded from April | Protects period logic |
| Privacy | Raw memo absent from JSON | Prevents unnecessary leakage |
| Error handling | Invalid amount raises `ValueError` | Prevents silent bad reports |
| Rendering | HTML escapes category labels | Prevents markup injection |

Tests should use fictional data. They should also be deterministic, meaning they do not depend on today's date, live APIs, or local secrets.

## 📚 Concept Walkthrough

| Edge Case | Expected Behavior |
|---|---|
| Empty month | Valid report with zero totals and a review signal |
| Invalid amount | Clear exception before report output |
| Mixed month rows | Include only requested period |
| Private memo field | Never copied into dashboard summary |
| Markup-like category | Escaped in HTML output |

The goal is not to test Python's standard library. The goal is to test your report policy.

## 💻 Code Example

This example tests a small report builder and privacy-minimized JSON output.

```python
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
```

These tests are intentionally small. Each one protects a specific report behavior.

## ⚠️ Common Mistakes

- Only testing the happy path.
- Letting tests depend on the current date.
- Checking that output exists but not checking the values inside it.
- Forgetting privacy assertions.
- Using real bank or account data in examples or tests.

## 💡 Reminder

For finance reports, a privacy leak is a failed quality gate, not a cosmetic issue.

## 🧼 Clean-Code Lens

- Keep fixtures short and fictional.
- Test calculations and output minimization separately.
- Use deterministic dates and amounts.
- Raise clear exceptions for malformed input.
- Prefer testing report objects before testing formatted HTML.

## 🧪 Practice Tasks

1. Add a test for an empty month with zero totals.
2. Add a test for a markup-like category that must be escaped in HTML.
3. Add a test for a malformed ISO date.
4. Add a privacy assertion that full file paths are not included in a shared report.

## ✅ Knowledge Check

1. Why are deterministic fixtures important for report tests?
2. Why should privacy be tested, not just reviewed manually?
3. What should happen when an amount cannot be parsed?
4. Why should tests include rows from the wrong month?
5. What is the risk of using real account data in course tests?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: repeatable tests, stable dates, no live dependencies
  CONSIDER: privacy is a correctness requirement
  WATCH: invalid input must fail before trusted output
  AVOID: real financial data in examples
END

PRACTICE
BEGIN
  ASSERT: zero income, zero expenses, record_count zero
  ASSERT: escaped category in HTML renderer
  RAISE: ValueError or date parsing failure
  MINIMIZE: source name without full path
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: decimal](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Report tests should cover calculations, boundaries, privacy, and malformed input.
- Fictional deterministic fixtures are enough to catch many report bugs.
- A report that leaks unnecessary private detail is not production-ready.

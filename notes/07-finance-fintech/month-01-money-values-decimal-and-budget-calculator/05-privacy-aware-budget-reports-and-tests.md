# 05 - Privacy-Aware Budget Reports and Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a small budget report without exposing private details.
- Write tests for totals and report structure.
- Explain why financial reports should minimize raw data.
- Convert `Decimal` values to strings for JSON output.
- Keep report generation separate from calculation.

## 🧠 Layman Explanation

A budget report should be like a receipt total, not a photo of your whole wallet. It can show useful facts without revealing every private detail behind them.

Good reports answer the question the reader needs answered and leave out data that creates risk.

> Mental model: financial reporting should be useful enough to review and limited enough to share safely.

## 🌍 Why This Matters

Finance and fintech teams handle sensitive information: names, accounts, balances, income, debt, invoices, subscriptions, and transaction notes. Even beginner tools should practice data minimization.

This lesson uses fictional category totals and tests the report shape. That gives learners a safe pattern for later dashboards, ledgers, and reconciliation reports.

## 📚 Concept Walkthrough

| Report Choice | Safer Beginner Approach | Why |
|---|---|---|
| Person name | Omit or use `fictional-user` | Avoid personal identification |
| Account number | Never include | Not needed for budget totals |
| Raw notes | Omit from summary | Notes can contain private context |
| Decimal values | Convert to strings in JSON | JSON has no native `Decimal` type |
| Tests | Check exact expected totals | Finance code needs deterministic proof |

## 💻 Code Example

```python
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
```

The report is deliberately aggregate. It does not publish individual raw budget lines because Month 01 does not need them for the learning goal.

## ⚠️ Common Mistakes

- Serializing `Decimal` by converting to `float`.
- Including raw transaction notes in a public portfolio report.
- Testing only that JSON exists instead of checking exact totals.
- Mixing report formatting into calculation functions.
- Claiming the report gives personal financial advice.

## 💡 Reminder

A report can be correct and still unsafe if it reveals too much.

## 🧼 Clean-Code Lens

- Convert `Decimal` to strings at the JSON boundary.
- Sort category names for stable output.
- Add a privacy note to generated artifacts.
- Test exact strings for expected money values.
- Keep report functions pure when possible.

## 🧪 Practice Tasks

1. Add a `generated_by` field with a non-personal value such as `month-01-budget-tool`.
2. Add a test that confirms category names are sorted in JSON output.
3. Remove raw labels from the report and explain why.
4. Add a Markdown report function with the same privacy note.
5. Write one test for a zero-expense report.

## ✅ Knowledge Check

1. Why does the JSON report convert `Decimal` values to strings?
2. What private fields should not appear in the report?
3. Why is sorted output useful for tests and reviews?
4. What does the privacy note communicate?
5. Why should tests check exact totals?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: JSON types, preserve cents, avoid float conversion
END

QUESTION 2
BEGIN
  CONSIDER: names, account numbers, raw notes, bank details
END

QUESTION 3
BEGIN
  CONSIDER: deterministic output, clean diffs, easier assertions
END

QUESTION 4
BEGIN
  CONSIDER: data minimization, safety boundary, reader trust
END

QUESTION 5
BEGIN
  CONSIDER: finance correctness, regression protection, auditability
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Consumer Financial Protection Bureau: Assess your spending](https://www.consumerfinance.gov/owning-a-home/prepare/assess-your-spending/)

## 🧭 Takeaways

- Financial reports should minimize data exposure.
- `Decimal` values should cross JSON boundaries as strings.
- Stable output is easier to test and audit.
- Privacy belongs in beginner examples, not just advanced systems.


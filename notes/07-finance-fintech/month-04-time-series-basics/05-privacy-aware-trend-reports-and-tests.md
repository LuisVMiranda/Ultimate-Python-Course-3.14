# 05 - Privacy-Aware Trend Reports and Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a minimized expense trend report.
- Exclude raw transaction descriptions from shared output.
- Write deterministic tests for monthly totals and trend signals.
- Check report structure with `unittest`.
- Explain why finance reports need privacy and evidence.

## 🧠 Layman Explanation

A trend report is like a summary page for a notebook. It should show the totals and patterns a reviewer needs, but it should not photocopy every private note in the notebook.

Tests are the ruler you place beside the report. They help prove the program grouped rows correctly and did not accidentally expose unnecessary details.

> Key mental model: a good finance report is useful because it is selective, not because it reveals everything.

## 🌍 Why This Matters

Financial records often contain sensitive context: names, medical references, account clues, locations, and household details. Even fictional course data should model data minimization, because the habit matters in real work.

| Report Field | Keep? | Reason |
|---|---|---|
| Month key | Yes | Needed for trend review |
| Category totals | Yes | Useful summary |
| Raw description | No | Often private and unnecessary |
| Moving-average signal | Yes | Useful observation if explained |
| Account number | No | Sensitive and unnecessary |

## 📚 Concept Walkthrough

Testing report code is easier when the report is structured data first and formatted output second. JSON-friendly dictionaries are simple to inspect in tests.

| Test Target | Example Assertion |
|---|---|
| Monthly totals | `groceries` total equals `150.00` |
| Missing months | `2026-02` appears with empty totals |
| Privacy | Raw descriptions do not appear |
| Signal | `2026-03` says `above moving average` |
| Metadata | Report says it is educational and fictional |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Dumping every source row into output | Exposes unnecessary detail | Report month/category summaries |
| Testing only printed text | Brittle and hard to inspect | Test structured report data |
| Forgetting metadata | Reviewers may overtrust the report | Label fictional educational output |
| Serializing `Decimal` directly | JSON does not support it by default | Convert to formatted text |
| Ignoring privacy in tests | Leaks can return later | Add negative assertions |

## 💡 Reminder

Privacy-aware reports are designed, not accidental. Decide what the report truly needs before writing output.

## 🧼 Clean-Code Lens

- Build reports as dictionaries before writing JSON.
- Convert `Decimal` values at the boundary.
- Include metadata that explains scope and limitations.
- Test both useful output and excluded private output.
- Keep tests deterministic with small fictional fixtures.

## 🧪 Practice Tasks

1. Add a `report_range` metadata field.
2. Add a test that checks `months` are sorted.
3. Add a `total` field for each month without exposing descriptions.
4. Write one negative assertion for an account-like string.
5. Explain why `Decimal` values are converted to text for JSON output.

## ✅ Knowledge Check

1. Why should raw transaction descriptions stay out of a shared trend report?
2. Why is structured data easier to test than printed output?
3. What problem appears when serializing `Decimal` directly to JSON?
4. Why should a report include an educational or fictional scope note?
5. What is a negative assertion in a privacy test?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: data minimization, structured output, Decimal serialization
  WATCH: privacy leak tests, scope metadata
END

PRACTICE
BEGIN
  ADD: metadata, sorted-month test, total field
  ASSERT: sensitive strings absent
END
```

## 🔗 Resources

- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Consumer Financial Protection Bureau: Protecting your finances](https://www.consumerfinance.gov/consumer-tools/fraud/)

## 🧭 Takeaways

- Shared reports should minimize financial detail.
- Tests should prove both calculation behavior and privacy boundaries.
- JSON output needs deliberate `Decimal` conversion.

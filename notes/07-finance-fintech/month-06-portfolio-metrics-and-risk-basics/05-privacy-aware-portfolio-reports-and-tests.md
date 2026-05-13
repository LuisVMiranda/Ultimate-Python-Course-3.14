# 05 - Privacy-Aware Portfolio Reports And Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a minimized portfolio report.
- Redact sensitive owner and account-like fields.
- Write deterministic tests for allocation and risk summaries.
- Keep report metadata honest about scope and limits.
- Separate calculation code from file-writing code.

## 🧠 Layman Explanation

A portfolio report is like a work badge: it should show enough to identify the work, but not every private detail about the person. A report can include total value and allocation weights without exposing account numbers, personal notes, or full owner details.

> Key mental model: a good finance report answers the business question while revealing the least sensitive data possible.

## 🌍 Why This Matters

Financial data is sensitive even when it is fictional in training. In real systems, portfolio reports may contain account names, holdings, strategy clues, tax lots, owner details, or provider identifiers. Testing helps prove calculations. Minimization helps reduce harm if a report is shared too widely.

| Report Area | Include | Avoid |
|---|---|---|
| Metadata | purpose, run date, limitations | raw API keys, owner notes |
| Holdings | symbol, asset class, value, weight | account number, full owner name |
| Risk | methodology and signal values | predictions or advice |
| Tests | deterministic fixtures | live provider calls |

## 📚 Concept Walkthrough

The safest pattern is to calculate first, then build a report from a small whitelist of fields. A whitelist is easier to review than deleting sensitive fields after the fact.

| Step | Purpose | Test Target |
|---|---|---|
| Calculate rows | Produce values and weights | Expected percentages |
| Redact owner | Prevent direct personal exposure | Masked output |
| Build report | Whitelist public fields | No private keys |
| Run tests | Lock behavior | Regression coverage |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Dumping whole objects to JSON | Private fields leak | Whitelist report fields |
| Using live accounts in tests | Sensitive and flaky | Use fictional fixtures |
| Testing only happy paths | Regressions hide in edge cases | Test redaction and invalid inputs |
| Omitting limitations | Report sounds authoritative | Include no-advice metadata |
| Mixing calculation and writing | Hard to test | Separate pure functions from I/O |

## 💡 Reminder

If a report field is not needed for the reader's decision, leave it out.

## 🧼 Clean-Code Lens

- Build reports from explicit dictionaries.
- Keep redaction small, deterministic, and tested.
- Do not log raw holdings or owner details.
- Keep tests local and repeatable.
- Make limitations part of the data, not only prose.

## 🧪 Practice Tasks

1. Add a `run_id` field that does not include personal data.
2. Add a test that account numbers are not included.
3. Add a report field that names the methodology.
4. Write a privacy review checklist for the capstone.
5. Add a failure test for a missing allocation field.

## ✅ Knowledge Check

1. Why is whitelisting safer than dumping full objects?
2. What should a minimized portfolio report include?
3. Why do tests need fictional fixtures?
4. What does redaction protect?
5. Why should limitations be stored in metadata?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: whitelist, minimum fields, deterministic fixtures, masking
  WATCH: private notes, account numbers, advice-like metadata
END

PRACTICE
BEGIN
  ADD: safe run_id, missing-field test, methodology field
  REVIEW: privacy checklist, report minimization
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Portfolio reports should be minimized by design.
- Tests should check privacy behavior, not only math.
- Finance metadata should state purpose, methodology, and limitations.

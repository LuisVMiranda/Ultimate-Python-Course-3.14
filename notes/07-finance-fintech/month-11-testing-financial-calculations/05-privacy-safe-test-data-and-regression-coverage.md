# Privacy-Safe Test Data and Regression Coverage

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create fictional test data that preserves useful shape without exposing real financial details.
- Write regression tests for financial bugs.
- Check privacy minimization in generated reports.
- Explain the difference between realistic fixtures and real customer data.

## 🧠 Layman Explanation

Good test data is like a practice fire drill. It should look enough like the real building to teach the right habits, but it should not put real people in danger.

For finance software, that means using fictional account labels, transaction IDs, descriptions, and amounts that exercise the rules without exposing actual accounts.

> Key mental model: test data should preserve the pattern, not the person.

## 🌍 Why This Matters

Testing with copied real financial data creates avoidable risk. Names, account numbers, merchant details, notes, balances, and transaction histories can reveal sensitive information even when the code never leaves a laptop.

| Need | Unsafe Shortcut | Safer Fixture |
|---|---|---|
| Test account format | Real account number | `acct-demo-001` |
| Test high-value amount | Real large transfer | Fictional `Decimal("2500.00")` |
| Test suspicious pattern | Real fraud case | Synthetic repeated small charges |
| Test report schema | Production export | Minimal local CSV with invented rows |
| Test prior bug | Customer example | Redrawn scenario with fake identifiers |

Regression coverage means that when a bug is found, you add a test that would fail if the bug came back.

## 📚 Concept Walkthrough

| Practice | Meaning | Example |
|---|---|---|
| Synthetic fixture | Invented but realistic data | Three fictional transactions |
| Minimization | Use only fields the test needs | Omit customer name if testing totals |
| Redaction assertion | Test output excludes sensitive fields | `account_id` not in report |
| Regression test | Preserve a fixed bug | Duplicate ID stays rejected |
| Failure message | Explain what broke | "Report leaked private_note" |

The best test fixtures are boring on purpose. They make the rule visible.

## 💻 Code Example

This example tests that a report builder summarizes fictional transactions without leaking raw notes.

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_label: str
    category: str
    amount: Decimal
    private_note: str


def summarize_by_category(transactions: list[Transaction]) -> dict[str, str]:
    totals: dict[str, Decimal] = {}
    for transaction in transactions:
        totals[transaction.category] = totals.get(transaction.category, Decimal("0.00")) + transaction.amount
    return {category: str(amount.quantize(Decimal("0.01"))) for category, amount in sorted(totals.items())}


def build_minimized_report(transactions: list[Transaction]) -> dict[str, object]:
    return {
        "schema_version": 1,
        "transaction_count": len(transactions),
        "totals_by_category": summarize_by_category(transactions),
        "privacy_note": "Raw account labels and private notes are excluded.",
    }


class PrivacySafeRegressionTests(unittest.TestCase):
    def test_report_excludes_account_labels_and_private_notes(self) -> None:
        transactions = [
            Transaction(
                "tx-demo-001",
                "acct-demo-checking",
                "utilities",
                Decimal("-75.25"),
                "Fictional note that should not leave the fixture",
            )
        ]

        report = build_minimized_report(transactions)
        report_text = repr(report)

        self.assertNotIn("acct-demo-checking", report_text, "Report leaked account label")
        self.assertNotIn("Fictional note", report_text, "Report leaked private note")

    def test_regression_duplicate_ids_are_detected_before_reporting(self) -> None:
        transactions = [
            Transaction("tx-demo-001", "acct-a", "food", Decimal("-10.00"), "demo"),
            Transaction("tx-demo-001", "acct-b", "food", Decimal("-12.00"), "demo"),
        ]

        ids = [transaction.transaction_id for transaction in transactions]

        self.assertNotEqual(len(ids), len(set(ids)), "Fixture should model duplicate ID bug")

    def test_category_totals_use_only_amount_and_category(self) -> None:
        transactions = [
            Transaction("tx-001", "acct-a", "food", Decimal("-10.00"), "private-a"),
            Transaction("tx-002", "acct-b", "food", Decimal("-2.50"), "private-b"),
        ]

        totals = summarize_by_category(transactions)

        self.assertEqual(totals, {"food": "-12.50"})


if __name__ == "__main__":
    unittest.main()
```

The duplicate-ID test above checks the fixture shape. In a real suite, the next step would be to call the validation function and assert that it rejects the duplicated IDs.

## ⚠️ Common Mistakes

- Copying real CSV exports into a test folder because they are convenient.
- Creating fixtures with realistic names, addresses, or account numbers that are not needed for the test.
- Testing privacy by only reviewing the screen manually.
- Adding a regression test that does not actually fail under the old bug.
- Letting large fixtures hide the one rule the test should explain.

## 💡 Reminder

When a financial bug is fixed, write the smallest synthetic example that would have caught it.

## 🧼 Clean-Code Lens

- Keep test fixtures minimal and intentional.
- Assert that reports omit fields that should stay private.
- Use fictional identifiers with obvious prefixes such as `demo`, `fixture`, or `sample`.
- Store expected report schemas in tests when schema stability matters.
- Make regression test names mention the old failure mode.

## 🧪 Practice Tasks

1. Turn the duplicate-ID fixture into a validation test that expects a `ValueError`.
2. Add a report field allowlist and test that only approved keys appear.
3. Create a synthetic fixture for a refund and ensure the total reflects it.
4. Write a regression test name for a past one-cent rounding bug.

## ✅ Knowledge Check

1. Why should finance tests avoid real customer data?
2. What does "preserve the pattern, not the person" mean?
3. What makes a regression test valuable?
4. Why should privacy expectations be asserted in tests?
5. How can large fixtures make tests worse?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: sensitive fields, privacy risk, unnecessary exposure
END

QUESTION 2
BEGIN
  CONSIDER: synthetic shape, fake identifiers, same edge case
END

QUESTION 3
BEGIN
  CONSIDER: previous bug, fail before fix, prevent return
END

QUESTION 4
BEGIN
  CONSIDER: report minimization, no manual-only review, leak detection
END

QUESTION 5
BEGIN
  CONSIDER: unclear rule, hidden expected result, maintenance burden
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Privacy-safe fixtures are fictional, minimal, and shaped for the rule under test.
- Regression tests turn discovered bugs into permanent checks.
- Finance report tests should assert both correctness and minimization.

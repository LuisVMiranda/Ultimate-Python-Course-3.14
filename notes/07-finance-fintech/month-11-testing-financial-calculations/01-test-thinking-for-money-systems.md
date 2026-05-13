# Test Thinking for Money Systems

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why money-like systems need tests around rules, not only functions.
- Turn financial expectations into clear test cases.
- Separate calculation code from input and output code.
- Write small `unittest` checks for totals and balance rules.

## 🧠 Layman Explanation

Testing a money program is like checking a receipt before you leave the store. You do not only ask, "Did the printer work?" You ask, "Do the item prices, discounts, taxes, and total agree?"

In Python, a financial test should do the same thing. It should check the rule the program promises to follow.

> Key mental model: a useful finance test protects a rule that would matter to a real person.

## 🌍 Why This Matters

Financial software can fail quietly. A wrong sign, duplicate transaction, float rounding issue, missing refund, or stale report can still produce a file that looks professional.

Professional teams test money-like code because:

| Risk | Test Response |
|---|---|
| Wrong total | Assert exact expected totals with `Decimal` |
| Missing transaction | Assert counts and identifiers |
| Sign mistake | Test income, expense, refund, and fee examples |
| Hidden side effect | Keep calculations pure and testable |
| Unclear failure | Use readable test names and messages |

This lesson uses fictional local data only. It is educational engineering practice, not banking, accounting, tax, investment, or compliance advice.

## 📚 Concept Walkthrough

| Testing Idea | Meaning | Finance Example |
|---|---|---|
| Invariant | A rule that must stay true | Debits plus credits produce the expected balance |
| Fixture | Known input used by tests | Three fictional ledger entries |
| Assertion | A checked expectation | `self.assertEqual(total, Decimal("25.00"))` |
| Regression test | A test for a bug that must not return | Duplicate transaction ID stays rejected |
| Unit boundary | The smallest useful behavior to test | `calculate_balance()` without file reading |

Good finance tests usually start from examples a human can verify by hand. If a learner cannot explain the expected result, the test is probably too vague.

## 💻 Code Example

The example below tests a tiny balance calculator. Notice that the calculation function does not read files, print output, or know about a command line.

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class LedgerEntry:
    entry_id: str
    kind: str
    amount: Decimal


def calculate_balance(entries: list[LedgerEntry]) -> Decimal:
    balance = Decimal("0.00")
    for entry in entries:
        if entry.kind == "income":
            balance += entry.amount
        elif entry.kind == "expense":
            balance -= entry.amount
        else:
            raise ValueError(f"Unknown entry kind: {entry.kind}")
    return balance


class BalanceTests(unittest.TestCase):
    def test_income_minus_expenses_returns_expected_balance(self) -> None:
        entries = [
            LedgerEntry("tx-001", "income", Decimal("100.00")),
            LedgerEntry("tx-002", "expense", Decimal("35.50")),
            LedgerEntry("tx-003", "expense", Decimal("10.25")),
        ]

        result = calculate_balance(entries)

        self.assertEqual(result, Decimal("54.25"))

    def test_unknown_entry_kind_is_rejected(self) -> None:
        entries = [LedgerEntry("tx-004", "transfer-ish", Decimal("12.00"))]

        with self.assertRaises(ValueError):
            calculate_balance(entries)


if __name__ == "__main__":
    unittest.main()
```

The expected balance is not guessed from the code. It comes from the business rule:

```text
100.00 - 35.50 - 10.25 = 54.25
```

That small habit matters. Tests should not simply repeat the implementation in a different shape.

## ⚠️ Common Mistakes

- Testing only the happy path and ignoring refunds, fees, zero values, and unknown categories.
- Building expected values by calling the same helper being tested.
- Using `float` for money assertions and then accepting tiny rounding drift as normal.
- Mixing file reading, printing, parsing, and calculation in one function, which makes tests brittle.
- Writing vague test names such as `test_balance` instead of naming the rule.

## 💡 Reminder

Start with a rule a human can explain, then write the smallest calculation function that lets Python check that rule.

## 🧼 Clean-Code Lens

- Keep financial calculations separate from input/output.
- Use `Decimal` values created from strings for money-like examples.
- Name tests after the behavior they protect.
- Include at least one failure-path test for invalid or unknown data.
- Avoid logging raw account-like identifiers in test failure messages.

## 🧪 Practice Tasks

1. Add a `refund` entry kind that increases the balance and write a test for it.
2. Write a test for an empty ledger and decide whether the expected balance should be `0.00`.
3. Add a validation function that rejects negative amounts and test both valid and invalid entries.
4. Rename a vague test in an older lesson so the name explains the protected rule.

## ✅ Knowledge Check

1. What is the difference between testing a function and testing a financial rule?
2. Why should expected values be easy to verify by hand in early finance tests?
3. What problem appears when calculation code also reads files and prints reports?
4. Why is `Decimal("100.00")` safer for money examples than `100.00`?
5. What should a regression test protect?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: behavior, invariant, user-impact, not only code path
END

QUESTION 2
BEGIN
  CONSIDER: trust, reviewability, simple arithmetic, expected result
END

QUESTION 3
BEGIN
  CONSIDER: hard isolation, brittle setup, side effects, unclear failures
END

QUESTION 4
BEGIN
  CONSIDER: decimal exactness, binary float drift, string construction
END

QUESTION 5
BEGIN
  CONSIDER: previous bug, future prevention, named edge case
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Finance tests should protect meaningful rules, not only execute code.
- Pure calculation functions are easier to test than mixed input/output functions.
- `Decimal` and hand-checkable fixtures make beginner financial tests more trustworthy.

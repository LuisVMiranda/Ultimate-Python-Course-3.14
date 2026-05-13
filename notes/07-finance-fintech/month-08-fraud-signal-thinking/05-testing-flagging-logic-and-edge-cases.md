# 05 - Testing Flagging Logic And Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write deterministic tests for suspicious-transaction rules.
- Test false-positive boundaries around thresholds.
- Verify privacy masking behavior.
- Use local fictional fixtures instead of live financial data.
- Keep tests focused on behavior rather than implementation trivia.

## 🧠 Layman Explanation

Testing fraud-signal logic is like checking the smoke alarm with planned examples. You need to know when it should beep, when it should stay quiet, and whether the message it gives is useful.

> Key mental model: a good test suite proves the review rules behave as documented, including the quiet cases.

False-positive tests are especially important. A rule that flags everything may look active, but it is not useful.

## 🌍 Why This Matters

Financial review tools can become noisy or unfair when rules are changed casually. Tests help protect threshold boundaries, reason codes, privacy rules, and report stability.

| Test Area | Example |
|---|---|
| Threshold boundary | `749.99` does not flag; `750.00` does |
| Reason code | High amount uses `HIGH_AMOUNT_REVIEW` |
| Quiet case | Normal daily activity produces no flag |
| Masking | Account IDs are not written raw |
| Determinism | JSON queue order is stable |

## 📚 Concept Walkthrough

Focus tests on promises the tool makes:

| Promise | Test Habit |
|---|---|
| Money thresholds are exact | Use `Decimal` values |
| Rules explain themselves | Assert reason codes |
| Reports minimize data | Assert masked identifiers |
| Fixtures are safe | Build fictional objects in tests |
| Output is repeatable | Sort before comparing |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import unittest

HIGH_AMOUNT_THRESHOLD = Decimal("750.00")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


@dataclass(frozen=True)
class ReviewFlag:
    subject_id: str
    account_id: str
    reason_code: str
    severity: str
    explanation: str


def high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="HIGH_AMOUNT_REVIEW",
        severity="medium",
        explanation=f"Amount {transaction.amount} is at or above {HIGH_AMOUNT_THRESHOLD}.",
    )


def mask_identifier(identifier: str, visible: int = 4) -> str:
    clean = identifier.strip().upper()
    if len(clean) <= visible:
        return "*" * len(clean)
    return f"{'*' * (len(clean) - visible)}{clean[-visible:]}"


class SuspiciousFlagTests(unittest.TestCase):
    def make_transaction(self, amount: str) -> Transaction:
        return Transaction(
            transaction_id="TXN-0001",
            account_id="ACCT-DEMO-99",
            occurred_on=date(2026, 5, 5),
            merchant="Fictional Shop",
            amount=Decimal(amount),
            channel="card",
        )

    def test_amount_below_threshold_is_not_flagged(self) -> None:
        self.assertIsNone(high_amount_rule(self.make_transaction("749.99")))

    def test_amount_at_threshold_is_flagged_with_reason_code(self) -> None:
        flag = high_amount_rule(self.make_transaction("750.00"))

        self.assertIsNotNone(flag)
        assert flag is not None
        self.assertEqual(flag.reason_code, "HIGH_AMOUNT_REVIEW")
        self.assertEqual(flag.severity, "medium")

    def test_identifier_masking_keeps_only_suffix(self) -> None:
        self.assertEqual(mask_identifier("ACCT-DEMO-99"), "********O-99")

    def test_short_identifier_is_fully_masked(self) -> None:
        self.assertEqual(mask_identifier("AB"), "**")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Testing only flagged cases | Misses false positives | Test quiet boundaries |
| Using floats in tests | Can hide money errors | Use `Decimal` strings |
| Depending on current date | Makes tests flaky | Use fixed dates |
| Testing private internals | Tests break after harmless refactors | Test outputs and reason codes |
| Using live account data | Privacy and consent risk | Use fictional fixtures |

## 💡 Reminder

For review tools, a quiet test can be as important as a loud one.

## 🧼 Clean-Code Lens

- Build fixtures with small helper methods.
- Assert reason codes rather than vague text only.
- Keep test data fictional and deterministic.
- Test threshold edges directly.
- Test privacy helpers as public behavior.

## 🧪 Practice Tasks

1. Add a test for an amount of `751.00`.
2. Add a test proving a normal card purchase stays quiet.
3. Add a test for lowercase account IDs passed into the masking helper.
4. Explain why `date.today()` would make this test suite weaker.
5. Write a test name for a daily velocity rule.

## ✅ Knowledge Check

1. Why should tests include below-threshold examples?
2. Why should financial tests avoid floats?
3. What makes a fixture safe for this course?
4. Why assert reason codes?
5. What privacy behavior is tested by `mask_identifier`?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: false positives, boundary behavior, quiet case
END

CHECK 2
BEGIN
  CONSIDER: exact decimal behavior, money-like values, Decimal strings
END

CHECK 3
BEGIN
  CONSIDER: fictional, local, deterministic, no real accounts
END

CHECK 4
BEGIN
  CONSIDER: stable reports, explainability, reviewer trust
END

CHECK 5
BEGIN
  CONSIDER: suffix only, raw ID hidden, short IDs fully masked
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Test both flagged and quiet cases.
- Boundary tests protect thresholds from accidental changes.
- Privacy helpers deserve direct tests.
- Deterministic fictional fixtures keep the lesson safe and repeatable.

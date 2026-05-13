# Decimal Assertions, Rounding, and Tolerances

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test exact money amounts with `Decimal`.
- Use `quantize()` to make rounding expectations explicit.
- Avoid float-style tolerance checks for ordinary currency totals.
- Write readable tests for percentages and derived metrics.

## 🧠 Layman Explanation

Rounding money is like deciding where a receipt must stop: cents, not endless digits. If two people round at different moments, they can both feel reasonable and still disagree by a cent.

Tests make the rounding rule visible. They say, "This calculation rounds here, using this rule, and the result must be this amount."

> Key mental model: rounding is a business rule, so put it in the test name and expected value.

## 🌍 Why This Matters

In finance and fintech work, small rounding mistakes can cause reconciliation gaps, customer support tickets, incorrect reports, or audit questions. Python's `decimal` module is designed for decimal arithmetic and exposes explicit rounding choices.

| Situation | Better Test Habit |
|---|---|
| Currency total | Assert exact `Decimal("12.34")` |
| Currency after division | Quantize to cents with a named rounding mode |
| Percentage display | Quantize to a documented number of places |
| Risk ratio or metric | Keep calculation precise, then test presentation rounding |
| Float-style drift | Avoid introducing floats into money calculations |

This lesson is about testing mechanics. It does not define accounting policy, tax policy, loan terms, trading rules, or regulated finance practice.

## 📚 Concept Walkthrough

| Tool | Meaning | Testing Use |
|---|---|---|
| `Decimal` | Decimal number type | Represent money-like values from strings |
| `quantize()` | Round to a fixed exponent | Round to cents with an explicit mode |
| `ROUND_HALF_UP` | Common "5 rounds up" behavior | Useful when a lesson chooses that policy |
| `ROUND_HALF_EVEN` | Banker's rounding default in many contexts | Useful when reducing cumulative bias |
| Exact assertion | `assertEqual()` | Best for currency after the rule is applied |

The important lesson is not that one rounding mode is always correct. The important lesson is that the program, test, and documentation must agree.

## 💻 Code Example

This example calculates a service fee and tests the exact cent result.

```python
from __future__ import annotations

import unittest
from decimal import Decimal, ROUND_HALF_UP


CENTS = Decimal("0.01")


def money(value: str) -> Decimal:
    return Decimal(value).quantize(CENTS, rounding=ROUND_HALF_UP)


def calculate_fee(amount: Decimal, rate: Decimal) -> Decimal:
    if amount < Decimal("0.00"):
        raise ValueError("amount cannot be negative")
    if rate < Decimal("0.00"):
        raise ValueError("rate cannot be negative")
    return (amount * rate).quantize(CENTS, rounding=ROUND_HALF_UP)


def percentage_change(previous: Decimal, current: Decimal) -> Decimal:
    if previous == Decimal("0.00"):
        raise ValueError("previous value cannot be zero")
    return ((current - previous) / previous * Decimal("100")).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


class DecimalFinanceTests(unittest.TestCase):
    def test_fee_rounds_to_cents_with_half_up_rule(self) -> None:
        fee = calculate_fee(money("19.99"), Decimal("0.029"))

        self.assertEqual(fee, Decimal("0.58"))

    def test_percentage_change_uses_documented_two_decimal_places(self) -> None:
        change = percentage_change(money("80.00"), money("84.20"))

        self.assertEqual(change, Decimal("5.25"))

    def test_percentage_change_rejects_zero_baseline(self) -> None:
        with self.assertRaises(ValueError):
            percentage_change(Decimal("0.00"), money("10.00"))


if __name__ == "__main__":
    unittest.main()
```

The tests do not say, "close enough to 0.58." For money after cent rounding, the expected result is exact.

## ⚠️ Common Mistakes

- Creating money values with `Decimal(19.99)` instead of `Decimal("19.99")`.
- Using `assertAlmostEqual()` for ordinary currency totals when the rule should produce exact cents.
- Rounding in the test differently than the production function.
- Hiding the rounding mode inside a long expression.
- Forgetting division edge cases such as a zero previous value.

## 💡 Reminder

When cents matter, test the cent rule directly. Use tolerance-like thinking only for metrics where the business meaning really allows it.

## 🧼 Clean-Code Lens

- Store common exponents such as `Decimal("0.01")` in named constants.
- Keep rounding policy close to the calculation that uses it.
- Use specific exceptions for invalid financial inputs.
- Test both the numeric result and the input boundary.
- Avoid mixing `Decimal`, `float`, and string formatting in the same calculation.

## 🧪 Practice Tasks

1. Add a test for a fee that lands exactly on a half-cent boundary.
2. Change the rounding mode to `ROUND_HALF_EVEN` in a copy of the example and update the expected result intentionally.
3. Add a function that calculates tax on a fictional invoice total and test the cent result.
4. Write one test that proves negative rates are rejected.

## ✅ Knowledge Check

1. Why should currency totals usually use exact assertions after rounding?
2. What does `quantize(Decimal("0.01"))` communicate in a finance calculation?
3. Why is `Decimal("19.99")` different from `Decimal(19.99)`?
4. When might a derived percentage need a documented display precision?
5. Why should zero baselines be tested in percentage-change functions?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: fixed cents, explicit rule, reconciliation, no float drift
END

QUESTION 2
BEGIN
  CONSIDER: cent exponent, rounding boundary, presentation rule
END

QUESTION 3
BEGIN
  CONSIDER: string exactness, binary float conversion, hidden digits
END

QUESTION 4
BEGIN
  CONSIDER: report readability, stable output, metric definition
END

QUESTION 5
BEGIN
  CONSIDER: division by zero, misleading infinite change, explicit failure
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Rounding policy is part of financial behavior and deserves tests.
- Money values should be built from strings and asserted exactly after rounding.
- Derived metrics need clear precision rules and edge-case tests.

# 02 - Decimal Values and Exact Money Input

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create `Decimal` values from strings.
- Explain why `Decimal("1.10")` is different from `Decimal(1.10)`.
- Validate simple money text before using it in calculations.
- Round money values to cents with `quantize()`.
- Write tests for money parsing edge cases.

## 🧠 Layman Explanation

Imagine copying a price from a receipt. If the receipt says `19.99`, you want the program to remember exactly `19.99`, not a nearby computer approximation.

That is why we feed money to `Decimal` as text. The string `"19.99"` is the receipt. A float like `19.99` is already a machine approximation before `Decimal` sees it.

> Mental model: for money, text input is the original receipt; floats are already a rounded translation.

## 🌍 Why This Matters

Many finance bugs start at the boundary where data enters the program. A CSV, form field, API response, or command-line argument usually arrives as text. Good finance code validates that text and converts it once, in a predictable place.

This lesson keeps the parser small so the rule is visible: accept clean decimal text, reject ambiguous input, and round intentionally.

## 📚 Concept Walkthrough

| Input | Meaning | Safe Handling |
|---|---|---|
| `"12.30"` | Clear cents value | Accept and preserve two cents digits |
| `"12"` | Whole currency unit | Accept and normalize to `12.00` |
| `"12.3"` | One cents digit | Accept and normalize to `12.30` |
| `"12.345"` | Fractional cents | Reject or route to explicit rounding policy |
| `12.30` as float | Already approximate | Do not use as money input |

## 💻 Code Example

```python
from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re
import unittest


CENTS = Decimal("0.01")
MONEY_TEXT = re.compile(r"^[0-9]+(?:\.[0-9]{1,2})?$")


def parse_money(text: str) -> Decimal:
    cleaned = text.strip()
    if not MONEY_TEXT.fullmatch(cleaned):
        raise ValueError("amount must be a non-negative decimal with at most two cents digits")
    try:
        return Decimal(cleaned).quantize(CENTS, rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise ValueError("amount is not a valid decimal") from exc


class MoneyParserTests(unittest.TestCase):
    def test_parse_whole_amount_as_cents(self) -> None:
        self.assertEqual(parse_money("42"), Decimal("42.00"))

    def test_parse_one_cent_digit(self) -> None:
        self.assertEqual(parse_money("42.5"), Decimal("42.50"))

    def test_reject_fractional_cents(self) -> None:
        with self.assertRaises(ValueError):
            parse_money("42.555")

    def test_reject_negative_amount(self) -> None:
        with self.assertRaises(ValueError):
            parse_money("-1.00")


if __name__ == "__main__":
    unittest.main()
```

The parser rejects negative values for this beginner budget tool. Later finance lessons will handle refunds, credits, reversals, and signed ledger entries with more structure.

## ⚠️ Common Mistakes

- Building `Decimal` from a float instead of a string.
- Letting any text pass into `Decimal` without a clear error message.
- Rounding hidden inside unrelated code.
- Accepting negative amounts before the data model explains credits and refunds.
- Forgetting tests for whole units, one-cent digit, too many digits, and malformed text.

## 💡 Reminder

The best place to prevent money bugs is the input boundary.

## 🧼 Clean-Code Lens

- Give the parser one job: text to `Decimal`.
- Keep the cents constant named and reusable.
- Raise `ValueError` with learner-readable messages.
- Test rejected values, not only happy paths.
- Avoid clever regular expressions when a simple one is enough.

## 🧪 Practice Tasks

1. Add a test for `"0.00"`.
2. Add a test for `" 15.25 "` with extra spaces.
3. Reject an empty string and confirm the error path works.
4. Explain why `"15.250"` should not pass this parser.
5. Write a comment that describes the rounding policy in plain English.

## ✅ Knowledge Check

1. Why should money input usually be converted from text?
2. What does `quantize(Decimal("0.01"))` do in this lesson?
3. Why does the parser reject `"42.555"`?
4. What exception type does the public parser raise for bad input?
5. Why are rejection tests important in finance code?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: exact source, avoid float approximation, receipt-like input
END

QUESTION 2
BEGIN
  CONSIDER: cents exponent, two decimal places, explicit rounding
END

QUESTION 3
BEGIN
  CONSIDER: fractional cent, unsupported policy, validation boundary
END

QUESTION 4
BEGIN
  CONSIDER: ValueError, clear message, caller handling
END

QUESTION 5
BEGIN
  CONSIDER: rejected input, edge cases, financial correctness
END
```

## 🔗 Resources

- [Python 3.14 `decimal`](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Convert money text to `Decimal` before calculation.
- Do not create money `Decimal` values from floats.
- Input validation is part of correctness.
- Tiny finance parsers deserve tests.


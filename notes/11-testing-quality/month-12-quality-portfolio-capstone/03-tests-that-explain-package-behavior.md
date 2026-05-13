# Tests That Explain Package Behavior

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write tests that explain package behavior instead of only chasing coverage.
- Connect test names to user-visible rules.
- Keep test data fictional and safe.
- Use tests as portfolio documentation.

## 🧠 Layman Explanation

A good test is a labeled demonstration. It tells a future reader, "When this situation happens, the package should behave this way."

Portfolio tests should be small enough to read but realistic enough to matter. A reviewer should understand both the business rule and the Python technique.

> Key mental model: a test name should explain the behavior that would break.

## 🌍 Why This Matters

Professional projects change. Tests help a team refactor code without silently changing important behavior. For a portfolio, tests also show how you think about requirements, boundaries, and failure cases.

This lesson uses a fictional receipt helper for support-tool billing examples. It avoids real financial advice, real customer data, real payment systems, and network calls.

## 📚 Concept Walkthrough

| Test Habit | Weak Version | Stronger Version |
|---|---|---|
| Name behavior | `test_total` | `test_total_rejects_negative_quantity` |
| Use safe data | Real customer invoice | Fictional item names and amounts |
| Check failures | Only happy path | Invalid input and public error message |
| Keep scope clear | Test many unrelated rules | One behavior per test |
| Explain value | Coverage only | Behavior plus risk protected |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class ReceiptLine:
    name: str
    quantity: int
    unit_price: Decimal


def line_total(line: ReceiptLine) -> Decimal:
    if not line.name.strip():
        raise ValueError("line name is required")
    if line.quantity < 1:
        raise ValueError("quantity must be at least 1")
    if line.unit_price < Decimal("0.00"):
        raise ValueError("unit price cannot be negative")
    return line.unit_price * line.quantity


def receipt_total(lines: list[ReceiptLine]) -> Decimal:
    if not lines:
        raise ValueError("at least one receipt line is required")
    total = Decimal("0.00")
    for line in lines:
        total += line_total(line)
    return total


def test_receipt_total_adds_fictional_lines() -> None:
    lines = [
        ReceiptLine("Support setup", 2, Decimal("25.00")),
        ReceiptLine("Training seat", 1, Decimal("15.50")),
    ]

    assert receipt_total(lines) == Decimal("65.50")


def test_line_total_rejects_negative_quantity() -> None:
    line = ReceiptLine("Support setup", 0, Decimal("25.00"))

    try:
        line_total(line)
    except ValueError as error:
        assert str(error) == "quantity must be at least 1"
    else:
        raise AssertionError("quantity below one should be rejected")
```

## ⚠️ Common Mistakes

- Writing tests with names that do not reveal the behavior.
- Using real customer names, account numbers, or payment details.
- Testing implementation details that users do not care about.
- Checking only successful paths.
- Adding many assertions to one test until failure output becomes unclear.

## 💡 Reminder

The best portfolio tests read like short examples of the package contract.

## 🧼 Clean-Code Lens

- Use `Decimal` for money-like fictional amounts.
- Keep validation errors public and specific.
- Separate `line_total()` from `receipt_total()` so each rule is testable.
- Use one primary behavior per test name.

## 🧪 Practice Tasks

1. Add a test for an empty receipt.
2. Add a test for a blank line name.
3. Add a small `format_receipt_total()` function and test its output.
4. Rename a vague test to describe the exact behavior it protects.
5. Write a note explaining why the data is fictional.

## ✅ Knowledge Check

1. Why are behavior-focused test names useful in a portfolio?
2. Why does the example use `Decimal` instead of `float` for money-like values?
3. Why should error messages avoid private details?
4. What is the risk of testing only successful paths?
5. How can tests act as documentation?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: reviewer, behavior, failure meaning
END

CHECK 2
BEGIN
  KEYWORDS: decimal arithmetic, exactness, money-like values
END

CHECK 3
BEGIN
  KEYWORDS: privacy, public error, no sensitive leak
END

CHECK 4
BEGIN
  KEYWORDS: invalid input, regressions, false confidence
END

CHECK 5
BEGIN
  KEYWORDS: executable examples, contract, expected behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: decimal](https://docs.python.org/3.14/library/decimal.html)
- [Official pytest documentation: assertions](https://docs.pytest.org/en/stable/how-to/assert.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Portfolio tests should explain behavior and risk.
- Fictional data keeps examples safe and shareable.
- Clear failure tests make validation rules visible.
- Coverage matters less than meaningful assertions.


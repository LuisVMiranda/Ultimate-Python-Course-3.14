# Columns, Types, And Conversion Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why CSV values start as text.
- Convert numeric columns intentionally.
- Track conversion errors without crashing the whole analysis.
- Choose `Decimal` for money-like values.
- Keep raw rows separate from typed records.

## 🧠 Layman Explanation

CSV files are text files. Even when a cell looks like `120.50`, Python reads it as the string `"120.50"` until you convert it. A type is the kind of value Python is working with, such as text, integer, decimal number, or date-like text.

> Key mental model: a conversion boundary is the doorway where raw text becomes trusted program data.

Professional data work makes that doorway visible. If a value cannot be converted, the code should say which row and column failed instead of hiding the problem.

## 🌍 Why This Matters

Analysts often receive files with `"N/A"`, empty cells, currency symbols, commas, or accidental words inside numeric columns. If code silently turns bad values into zero, the report may look polished while being wrong.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Raw value | Text from the file | `"120.50"` |
| Typed value | Converted Python value | `Decimal("120.50")` |
| Conversion | Changing text into a useful type | Text amount to decimal amount |
| Conversion error | Value does not match expected type | `"unknown"` in an amount column |
| Boundary | Place where conversion happens | A function named `parse_sale_row` |

## 💻 Code Example

```python
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class SaleRecord:
    sale_id: str
    region: str
    amount: Decimal


def parse_amount(raw_amount: str, row_number: int) -> Decimal:
    cleaned = raw_amount.strip()
    if not cleaned:
        raise ValueError(f"Row {row_number}: amount is missing")

    try:
        return Decimal(cleaned)
    except InvalidOperation as error:
        raise ValueError(f"Row {row_number}: invalid amount {raw_amount!r}") from error


def parse_sale_row(row: dict[str, str], row_number: int) -> SaleRecord:
    return SaleRecord(
        sale_id=row["sale_id"].strip(),
        region=row["region"].strip(),
        amount=parse_amount(row["amount"], row_number),
    )


raw_row = {"sale_id": "S001", "region": "North", "amount": "120.50"}
record = parse_sale_row(raw_row, row_number=2)
print(record.amount + Decimal("10.00"))
```

`row_number=2` is useful because row 1 is usually the CSV header. Error messages should guide a human back to the file.

## 🧾 Type Choices

| Data Meaning | Good Beginner Type | Watch Out |
|---|---|---|
| Identifier | `str` | Do not convert IDs just because they contain digits |
| Count | `int` | Reject decimals and blanks intentionally |
| Money-like amount | `Decimal` | Avoid binary floating-point surprises |
| Ratio or measurement | `float` | Document rounding and precision limits |
| Category | `str` | Normalize spaces and consistent spelling |

## ⚠️ Common Mistakes

- Treating all number-looking values as numbers, including IDs.
- Using `float` for money-like amounts without discussing precision.
- Converting invalid values to zero and hiding data quality problems.
- Losing row numbers in error messages.
- Mixing raw dictionaries and typed records in the same processing step.

## 💡 Reminder

Do not trust a value because it looks numeric. Convert it intentionally and keep evidence when conversion fails.

## 🧼 Clean-Code Lens

- Use one parser function per row type.
- Keep parsing errors specific and human-readable.
- Use `Decimal` for sale amounts, invoice values, and balances.
- Store typed records in dataclasses when that improves clarity.
- Keep raw row inspection available for debugging, but do not expose private fields in public reports.

## 🧪 Practice Tasks

1. Add a `quantity` column and parse it as an integer.
2. Reject negative sale amounts unless your scenario documents refunds.
3. Write a short note explaining why `sale_id` should remain text.
4. Add a list that collects conversion errors instead of stopping at the first one.
5. Decide whether `discount_rate` should be `Decimal` or `float`, and explain why.

## ✅ Knowledge Check

1. Why does a CSV amount start as a string?
2. What is a conversion boundary?
3. Why is `Decimal` useful for money-like values?
4. Why should conversion errors include row numbers?
5. Why might an ID that looks numeric still stay as `str`?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: strip, int, ValueError, row number
END

TASK 2
BEGIN
  CONSIDER: amount < 0, business rule, refunds exception
END

TASK 3
BEGIN
  CONSIDER: leading zeros, identifier not measurement, no arithmetic
END

TASK 4
BEGIN
  CONSIDER: errors list, try/except around parser, continue carefully
END

TASK 5
BEGIN
  CONSIDER: precision need, reporting purpose, documented rounding
END
```

## 🔗 Resources

- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 Built-in Types documentation](https://docs.python.org/3.14/library/stdtypes.html)

## 🧭 Takeaways

- CSV values are text until converted.
- Conversion is a quality-control step.
- Money-like values deserve careful numeric types.
- Clear parser functions make reports easier to trust.

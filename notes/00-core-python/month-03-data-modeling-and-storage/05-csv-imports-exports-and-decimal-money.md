# 05 - CSV Imports, Exports, And Decimal Money

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when CSV is a good exchange format.
- Read CSV rows with `csv.DictReader`.
- Export simple report rows with `csv.DictWriter`.
- Parse invoice-like money values with `Decimal`.
- Validate spreadsheet data before trusting it.

## 🧠 Layman Explanation

CSV is a plain-text spreadsheet. Each row is a line, and each column is separated by commas or another delimiter.

It is easy to share, but it is not automatically safe or correct. A spreadsheet cell that looks like a number is still text until your program parses and validates it.

> Mental model: CSV is convenient for exchange, not a guarantee of clean data.

## 🌍 Why This Matters

CSV is everywhere in business work:

- Exported invoice lines.
- Customer lists from office tools.
- Bank-like transaction reports.
- Inventory files.
- Data science input files.
- QA test cases.

A junior Python developer is often asked to turn messy CSV data into clean records. The professional habit is to validate each row and report clear errors.

## 📚 JSON Versus CSV

| Format | Best For | Weakness |
|---|---|---|
| JSON | Nested application state | Less comfortable for spreadsheets |
| CSV | Rows and columns | Weak at nested data |
| JSON | Contacts with nested invoices | Can be verbose |
| CSV | Invoice line imports | Every value arrives as text |
| CSV | Reports for business users | Formulas and private data need care |

## 💵 Parse Money With `Decimal`

```python
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENTS = Decimal("0.01")


def parse_money(raw: str, field_name: str) -> Decimal:
    try:
        value = Decimal(raw.strip())
    except InvalidOperation as error:
        raise ValueError(f"{field_name} must be a decimal number.") from error

    if value < Decimal("0.00"):
        raise ValueError(f"{field_name} cannot be negative.")

    return value.quantize(CENTS, rounding=ROUND_HALF_UP)
```

Using `Decimal("19.99")` preserves the decimal value people expect in invoice-like calculations.

## 💻 Import Invoice Lines From CSV

```python
import csv
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True, slots=True)
class InvoiceLine:
    description: str
    quantity: int
    unit_price: Decimal

    def total(self) -> Decimal:
        return self.unit_price * self.quantity


def parse_positive_int(raw: str, field_name: str) -> int:
    try:
        value = int(raw.strip())
    except ValueError as error:
        raise ValueError(f"{field_name} must be a whole number.") from error

    if value <= 0:
        raise ValueError(f"{field_name} must be greater than zero.")
    return value


def invoice_line_from_row(row: dict[str, str], row_number: int) -> InvoiceLine:
    try:
        description = row["description"].strip()
        quantity_text = row["quantity"]
        unit_price_text = row["unit_price"]
    except KeyError as error:
        raise ValueError(f"Row {row_number} is missing a required column.") from error

    if not description:
        raise ValueError(f"Row {row_number} has an empty description.")

    return InvoiceLine(
        description=description,
        quantity=parse_positive_int(quantity_text, f"Row {row_number} quantity"),
        unit_price=parse_money(unit_price_text, f"Row {row_number} unit price"),
    )


def read_invoice_lines(path: Path) -> list[InvoiceLine]:
    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        required_columns = {"description", "quantity", "unit_price"}

        if reader.fieldnames is None:
            raise ValueError("CSV file must include a header row.")
        if not required_columns.issubset(reader.fieldnames):
            raise ValueError("CSV file is missing required invoice columns.")

        lines: list[InvoiceLine] = []
        for row_number, row in enumerate(reader, start=2):
            lines.append(invoice_line_from_row(row, row_number))

    return lines
```

The row number starts at `2` because row `1` is the header.

## 📤 Export A Small Invoice Report

```python
def write_invoice_summary(path: Path, lines: list[InvoiceLine]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["description", "quantity", "unit_price", "line_total"],
        )
        writer.writeheader()

        for line in lines:
            writer.writerow(
                {
                    "description": line.description,
                    "quantity": line.quantity,
                    "unit_price": str(line.unit_price),
                    "line_total": str(line.total()),
                }
            )
```

This export writes text values that spreadsheet tools can open. For real accounting systems, requirements are stricter, but the clean habit starts here.

## ⚠️ Spreadsheet And Privacy Risks

| Risk | Example | Safer Habit |
|---|---|---|
| Wrong columns | `price` instead of `unit_price` | Check headers |
| Bad quantity | `two` or `0` | Parse and validate |
| Float money | `19.99` as `float` | Use `Decimal` from text |
| Private rows | Customer names in sample files | Use fake data in lessons and repos |
| Spreadsheet formulas | Cell begins with `=` | Treat imported cells as text and validate |

## 🎓 Degree-Level Extension: Reconciliation and Audit Trails

Financial-style data needs more than arithmetic. It needs reconciliation: proving that separate calculations agree.

| Check | Purpose | Example |
|---|---|---|
| Row validation | Reject impossible line items | Quantity must be positive |
| Line total | Verify each row's calculation | `quantity * unit_price` |
| Invoice total | Sum trusted line totals | `subtotal = sum(lines)` |
| Export total | Confirm exported data matches internal total | CSV report agrees with model |
| Audit note | Preserve import evidence | Keep source filename and rejected-row count |

### Reconciliation Example

```python
from decimal import Decimal


def reconcile_invoice_total(line_totals: list[Decimal], expected_total: Decimal) -> bool:
    actual_total = sum(line_totals, Decimal("0"))
    return actual_total == expected_total
```

For real systems, reconciliation failures should not be silently rounded away. They should produce a clear error, a rejected import, or a manual review path.

### Design Review Questions

- Which total is the source of truth?
- Are rejected rows counted and reported?
- Are currency assumptions explicit?
- Is rounding applied once at the correct boundary?
- Could opening the CSV in a spreadsheet change how values appear?

## ⚠️ Common Mistakes

- Assuming CSV cells already have the right Python types.
- Parsing invoice prices with `float`.
- Ignoring missing or misspelled headers.
- Letting one unclear row error hide the row number.
- Exporting private customer data into sample files.
- Mixing CSV parsing, invoice calculations, and menu prompts in one function.

## 💡 Reminder

CSV data is external input. Validate every row before your program trusts it.

## 🧼 Clean-Code Lens

- Keep row parsing in its own function.
- Include row numbers in error messages.
- Parse money from text into `Decimal`.
- Use `newline=""` when opening CSV files with Python's `csv` module.
- Keep import, validation, calculation, and export as separate functions.
- Avoid swallowing malformed-row errors unless you intentionally collect them for a report.

## 🧪 Advanced Practice Lab

Design a CSV import review for a file received from another department.

| Review Step | What To Check | Why It Matters |
|---|---|---|
| Header check | Required columns are present exactly once | Prevents shifted or ambiguous fields |
| Type conversion | Quantity and price parse cleanly | Stops text from entering money logic |
| Formula defense | Suspicious spreadsheet formula prefixes are rejected or escaped | Reduces spreadsheet-injection risk |
| Reconciliation | Imported totals match expected totals | Finds missing or altered rows |
| Audit summary | Accepted and rejected counts are recorded | Makes import quality visible |

The final output of this lab should be a short import policy. It should say when to reject the whole file, when to skip a row, and when to require manual review.

## 🧪 Practice Tasks

1. Create a sample CSV header for invoice lines.
2. Write a parser that rejects zero quantity.
3. Add a test for invalid money text.
4. Export invoice line totals to a summary CSV file.
5. Explain why CSV is a poor format for deeply nested data.

## ✅ Knowledge Check

1. Why does every CSV value need parsing?
2. Why is `Decimal` better than `float` for invoice-like values?
3. What does `csv.DictReader` give you?
4. Why should CSV error messages include row numbers?
5. When is JSON a better choice than CSV?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: description, quantity, unit_price
END

TASK 2
BEGIN
  CONSIDER: int conversion, less than or equal zero, ValueError
END

TASK 3
BEGIN
  CONSIDER: InvalidOperation path, parse_money, assert raises
END

TASK 4
BEGIN
  CONSIDER: DictWriter, header, str Decimal, line.total
END

TASK 5
BEGIN
  CONSIDER: rows and columns, nested invoices, repeated line groups
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: text cells, exact decimal arithmetic, row dictionaries, debugging import files, nested structure
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 Tutorial: Reading and Writing Files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- CSV is useful for row-and-column exchange.
- Every CSV cell arrives as text.
- Invoice-like values should use `Decimal`.
- Header checks and row-numbered errors save debugging time.
- CSV imports can contain private or malformed data.

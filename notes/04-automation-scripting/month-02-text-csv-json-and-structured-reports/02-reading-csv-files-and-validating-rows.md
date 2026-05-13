# 02 - Reading CSV Files and Validating Rows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read CSV files with `csv.DictReader`.
- Validate required headers before trusting rows.
- Convert raw row dictionaries into structured records.
- Collect row-level errors without crashing the whole run.
- Explain why CSV files from different tools can behave differently.

## 🧠 Layman Explanation

A CSV file is a table saved as plain text. Each line is usually one row, and commas usually separate the columns. The word "usually" matters because CSV files are not as simple as they look. Spreadsheet tools may use quoting, different delimiters, blank rows, or surprising encodings.

Validation is the checklist you run before acting on the table.

> Key mental model: reading a CSV is not the same as trusting a CSV.

## 🌍 Why This Matters

Automation scripts often start with CSV exports from support systems, CRMs, payroll tools, ecommerce dashboards, analytics systems, and spreadsheets. If the script accepts missing headers or malformed rows silently, it can create bad reports or bad decisions.

Professional scripts should tell the user which rows were accepted, which were rejected, and why.

## 📚 Concept Walkthrough

| Step | Purpose | Example |
|---|---|---|
| Open with `newline=""` | Lets the `csv` module handle line endings correctly | Windows and spreadsheet exports |
| Use `DictReader` | Reads each row by column name | `row["email"]` |
| Check headers | Fails early when the file shape is wrong | Missing `customer_id` |
| Validate rows | Finds bad values with row numbers | Blank email on row 4 |
| Return a summary | Keeps the run reviewable | accepted, rejected, errors |

## 💻 Code Example

```python
from __future__ import annotations

import csv
import io
import unittest
from dataclasses import dataclass


REQUIRED_HEADERS = {"customer_id", "name", "email", "status"}


@dataclass(frozen=True)
class CustomerRow:
    customer_id: str
    name: str
    email: str
    status: str


@dataclass(frozen=True)
class RowError:
    row_number: int
    message: str


def validate_headers(fieldnames: list[str] | None) -> None:
    headers = set(fieldnames or [])
    missing = sorted(REQUIRED_HEADERS - headers)
    if missing:
        raise ValueError(f"Missing required headers: {', '.join(missing)}")


def parse_customer_row(row: dict[str, str], row_number: int) -> CustomerRow:
    customer_id = row["customer_id"].strip()
    name = row["name"].strip()
    email = row["email"].strip().casefold()
    status = row["status"].strip().casefold()

    if not customer_id:
        raise ValueError(f"Row {row_number}: customer_id is required.")
    if "@" not in email:
        raise ValueError(f"Row {row_number}: email must contain @.")
    if status not in {"active", "inactive", "pending"}:
        raise ValueError(f"Row {row_number}: unsupported status {status!r}.")

    return CustomerRow(customer_id, name, email, status)


def read_customers(csv_text: str) -> tuple[list[CustomerRow], list[RowError]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    validate_headers(reader.fieldnames)

    customers: list[CustomerRow] = []
    errors: list[RowError] = []
    for row_number, row in enumerate(reader, start=2):
        try:
            customers.append(parse_customer_row(row, row_number))
        except ValueError as error:
            errors.append(RowError(row_number, str(error)))
    return customers, errors


class CsvReadingTests(unittest.TestCase):
    def test_reads_valid_rows_and_reports_bad_rows(self) -> None:
        text = (
            "customer_id,name,email,status\n"
            "C001,Ana Silva,ANA@example.com,Active\n"
            "C002,Ben Lee,missing-email,Active\n"
        )
        customers, errors = read_customers(text)
        self.assertEqual(1, len(customers))
        self.assertEqual("ana@example.com", customers[0].email)
        self.assertEqual(1, len(errors))
        self.assertIn("Row 3", errors[0].message)

    def test_missing_header_fails_before_rows(self) -> None:
        with self.assertRaisesRegex(ValueError, "Missing required headers"):
            read_customers("customer_id,name,email\nC001,Ana,a@example.com\n")


if __name__ == "__main__":
    unittest.main()
```

The example uses `io.StringIO` so the behavior is easy to test. A file-based version would open the path with `newline=""` and `encoding="utf-8"`.

## ⚠️ Common Mistakes

- Assuming the first row has the expected headers without checking.
- Treating row numbers as zero-based when reporting errors to spreadsheet users.
- Letting one invalid row crash the entire cleanup run.
- Forgetting that `csv.DictReader` values arrive as strings.
- Logging full private row contents instead of focused error messages.

## 💡 Reminder

Good CSV automation tells the truth about the file shape before it talks about results.

## 🧼 Clean-Code Lens

- Validate headers in one function.
- Parse one row in one function.
- Keep accepted rows and rejected-row errors separate.
- Include row numbers in error messages.
- Avoid printing raw private values in public logs.

## 🧪 Practice Tasks

1. Add a required `department` header and update the missing-header test.
2. Reject blank names with a row-numbered error.
3. Add support for a blank optional `notes` column without failing.
4. Write a test for a CSV with two bad rows.

## ✅ Knowledge Check

1. Why should CSV files be opened with `newline=""` when reading from disk?
2. What does `csv.DictReader` give you that `csv.reader` does not?
3. Why should row errors include spreadsheet-style row numbers?
4. Why are CSV values still strings even when they look numeric?
5. Why should invalid rows be collected instead of ignored?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: line-ending handling, column names, user review, explicit conversion, visible rejected rows
END

PRACTICE
BEGIN
  EXTEND: required headers, blank-name check, optional notes, multiple errors
  WATCH: do not expose full private rows
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `io` documentation](https://docs.python.org/3.14/library/io.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- CSV parsing needs validation, not blind trust.
- `DictReader` makes row code clearer.
- Header checks catch wrong files early.
- Row-level errors make cleanup reviewable.
- Tests are easier when parsing logic accepts text or file-like inputs.


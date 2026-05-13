# 03 - Writing Clean CSV Outputs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write cleaned records with `csv.DictWriter`.
- Keep output columns predictable.
- Preserve raw input files by writing cleaned files separately.
- Count accepted and rejected rows.
- Avoid common spreadsheet-export surprises.

## 🧠 Layman Explanation

Writing a clean CSV is like handing someone a corrected spreadsheet copy while keeping the original in a folder. The original proves what you received. The cleaned file proves what your script prepared.

Never overwrite raw input during beginner automation. It removes evidence and makes mistakes harder to reverse.

> Key mental model: raw files are evidence; cleaned files are products.

## 🌍 Why This Matters

Teams often need CSV cleanup before importing contacts, analyzing sales, preparing audit evidence, or sending a report to another department. A cleaned file should be predictable enough that another tool can read it without guessing.

Output order, header names, newline handling, and encoding all matter.

## 📚 Concept Walkthrough

| Output Concern | Professional Habit |
|---|---|
| Column order | Define `fieldnames` explicitly |
| Encoding | Write with `encoding="utf-8"` |
| Newlines | Open files with `newline=""` for CSV |
| Extra fields | Do not allow surprise columns into public output |
| Raw data | Keep original input unchanged |

## 💻 Code Example

```python
from __future__ import annotations

import csv
import io
import unittest
from dataclasses import asdict, dataclass


CLEAN_HEADERS = ["customer_id", "name", "email", "status"]


@dataclass(frozen=True)
class CleanCustomer:
    customer_id: str
    name: str
    email: str
    status: str


def write_clean_customers(customers: list[CleanCustomer]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=CLEAN_HEADERS)
    writer.writeheader()
    for customer in customers:
        writer.writerow(asdict(customer))
    return output.getvalue()


def cleanup_summary(accepted: int, rejected: int) -> str:
    return f"accepted={accepted}; rejected={rejected}"


class CsvWritingTests(unittest.TestCase):
    def test_writes_headers_and_rows_in_stable_order(self) -> None:
        csv_text = write_clean_customers(
            [
                CleanCustomer("C001", "Ana Silva", "ana@example.com", "active"),
                CleanCustomer("C002", "Ben Lee", "ben@example.com", "pending"),
            ]
        )
        lines = csv_text.splitlines()
        self.assertEqual("customer_id,name,email,status", lines[0])
        self.assertIn("C001,Ana Silva,ana@example.com,active", lines[1])

    def test_summary_counts_are_clear(self) -> None:
        self.assertEqual("accepted=2; rejected=1", cleanup_summary(2, 1))


if __name__ == "__main__":
    unittest.main()
```

When writing to disk, use this pattern:

```python
from pathlib import Path


def write_text_to_path(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
```

For direct `csv.DictWriter` file output, open the file with `newline=""` and `encoding="utf-8"`.

## ⚠️ Common Mistakes

- Overwriting the original export.
- Letting dictionaries decide output column order by accident.
- Writing extra private columns to a public cleaned file.
- Forgetting to create the output folder first.
- Mixing report text and cleaned CSV data in the same file.

## 💡 Reminder

A cleaned CSV should be boring: stable headers, stable order, explicit encoding, and no surprise fields.

## 🧼 Clean-Code Lens

- Use one constant for output headers.
- Convert structured records to dictionaries only at the output boundary.
- Keep output writing separate from row validation.
- Create output folders intentionally.
- Test the header row and at least one data row.

## 🧪 Practice Tasks

1. Add a `source_file` field to the summary but not to the cleaned CSV.
2. Write a function that builds an output path such as `cleaned/customers-clean.csv`.
3. Add a test that rejects unexpected fields before writing.
4. Add a second output for rejected-row summaries without raw private values.

## ✅ Knowledge Check

1. Why should output field names be defined explicitly?
2. Why should raw inputs not be overwritten?
3. What does `newline=""` help with in CSV file writing?
4. Why is a cleaned CSV different from a report?
5. Why should private columns be excluded from public outputs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: stable schema, evidence preservation, csv newline handling, data vs explanation, privacy boundary
END

PRACTICE
BEGIN
  EXTEND: summary metadata, output path builder, field validation, rejected-row report
  VERIFY: header order remains stable
END
```

## 🔗 Resources

- [Python 3.14 `csv.DictWriter` documentation](https://docs.python.org/3.14/library/csv.html#csv.DictWriter)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses.asdict` documentation](https://docs.python.org/3.14/library/dataclasses.html#dataclasses.asdict)

## 🧭 Takeaways

- Cleaned output is a product, not the raw source.
- Stable headers make automation predictable.
- Separate data files from human reports.
- Encoding and newline choices affect reliability.
- Output tests protect downstream users.


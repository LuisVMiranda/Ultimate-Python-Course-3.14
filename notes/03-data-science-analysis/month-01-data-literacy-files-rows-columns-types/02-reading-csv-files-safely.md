# Reading CSV Files Safely

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a CSV file is and why it is common.
- Read CSV rows with `csv.DictReader`.
- Validate required headers before analysis.
- Handle missing files and empty files clearly.
- Avoid unsafe assumptions about file paths and raw data.

## 🧠 Layman Explanation

A CSV file is a plain-text table. Each line is usually one row, and commas usually separate the columns. Spreadsheet tools, databases, reports, and business systems often export CSV because it is simple and widely supported.

> Key mental model: CSV is easy to move between tools, but that does not mean every CSV is clean, complete, or safe to trust.

Python's `csv` module knows how to handle common quoting and delimiter rules better than splitting each line with `line.split(",")`. That matters because real values may contain commas inside quoted text.

## 🌍 Why This Matters

In analyst work, CSV files arrive from ticket systems, sales tools, surveys, exports, vendors, and coworkers. Professional code should fail clearly when a file is missing, headers are wrong, or the structure is not what the report expects.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| CSV | Text table format | Export from spreadsheets or databases |
| Delimiter | Character separating fields | Usually comma, sometimes tab or semicolon |
| Header | First row of column names | Maps each value to a meaning |
| `DictReader` | CSV reader that creates dictionaries | Access `row["region"]` instead of `row[2]` |
| `newline=""` | File-opening setting recommended by docs | Lets `csv` handle newlines correctly |

## 💻 Code Example

```python
import csv
from pathlib import Path


REQUIRED_HEADERS = {"sale_id", "region", "amount"}


def load_sales_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")

    with path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        headers = set(reader.fieldnames or [])

        missing_headers = REQUIRED_HEADERS - headers
        if missing_headers:
            names = ", ".join(sorted(missing_headers))
            raise ValueError(f"Missing required headers: {names}")

        return [row for row in reader]


sample_path = Path("sales.csv")
if sample_path.exists():
    rows = load_sales_rows(sample_path)
    print(f"Loaded {len(rows)} sales rows.")
else:
    print("Create sales.csv with sale_id, region, and amount headers first.")
```

This function checks the path and headers before returning rows. It still returns strings, because CSV files store text. Type conversion belongs in a later step.

## 🧪 Header Review

| Header Problem | Risk | Safer Response |
|---|---|---|
| Missing `amount` | Numeric summary cannot run | Stop with a clear error |
| Extra `email` | Privacy-sensitive data may appear | Flag for review before reporting |
| Renamed `region_name` | Code may silently use the wrong field | Require a documented mapping |
| Blank header | Column meaning is unknown | Reject the file |

## ⚠️ Common Mistakes

- Using `line.split(",")` for CSV parsing.
- Assuming every CSV has the expected headers.
- Opening CSV files without `newline=""`.
- Converting values while loading, before validation is clear.
- Printing raw rows that may contain private values.

## 💡 Reminder

Load first, validate structure second, convert types third. Keep those steps separate.

## 🧼 Clean-Code Lens

- Accept a `Path` instead of hardcoding a filename inside the function.
- Put required headers in one constant.
- Raise clear errors that tell the learner what to fix.
- Keep file reading separate from business interpretation.
- Use UTF-8 unless the data source documents another encoding.

## 🧪 Practice Tasks

1. Create a small `sales.csv` with headers `sale_id`, `region`, and `amount`.
2. Add a required `product` header and update the validation set.
3. Write down what error should appear if `amount` is missing.
4. Add a check that rejects blank header names.
5. Explain why the function returns strings instead of numbers.

## ✅ Knowledge Check

1. Why is `csv.DictReader` safer than manually splitting lines?
2. What does `newline=""` help the `csv` module do?
3. Why should code validate headers before analysis?
4. Why should type conversion happen after loading?
5. What privacy problem can appear when printing raw rows?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: header row, two or three sample rows, no private data
END

TASK 2
BEGIN
  CONSIDER: REQUIRED_HEADERS, missing_headers, clear error
END

TASK 3
BEGIN
  CONSIDER: ValueError, missing header name, stop early
END

TASK 4
BEGIN
  CONSIDER: reader.fieldnames, strip, empty string
END

TASK 5
BEGIN
  CONSIDER: CSV text, explicit conversion boundary, better errors
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Exceptions tutorial](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- CSV is common, but not automatically clean.
- `DictReader` makes row access clearer and less fragile.
- Header validation prevents quiet report errors.
- Raw data can contain private values, so inspect with care.

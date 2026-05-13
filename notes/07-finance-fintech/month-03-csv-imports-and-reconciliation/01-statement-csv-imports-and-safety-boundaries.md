# 01 - Statement CSV Imports and Safety Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why bank-statement CSV imports need careful boundaries.
- Identify required columns before trusting financial rows.
- Use `csv.DictReader` with fictional statement data.
- Separate import checks from reconciliation logic.
- Describe why this lesson is educational, not financial advice.

## 🧠 Layman Explanation

A CSV statement is like a stack of receipts copied into a spreadsheet. It may look organized, but a missing column, swapped sign, repeated row, or private note can make a report wrong.

> Key mental model: imported financial data is untrusted until the program proves the shape, signs, and dates are usable.

In this course, every statement is fictional and local. The goal is to learn safe software habits, not to connect to a bank or make financial decisions for someone.

## 🌍 Why This Matters

Many analyst and operations jobs involve exported CSV files. A professional import tool must be strict enough to catch bad files, but clear enough that a teammate can fix the input.

| Boundary | Beginner Mistake | Professional Habit |
|---|---|---|
| File source | Trust the filename | Treat every import as untrusted data. |
| Columns | Assume the headers exist | Check required headers first. |
| Amount signs | Guess income or expense | Document sign conventions. |
| Descriptions | Print everything | Minimize private detail in reports. |
| Errors | Crash with a traceback | Return useful row-level messages. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| CSV import | Reading rows from a comma-separated file | Load statement exports from a bank-like system |
| Schema | Expected column names and meanings | Require `posted_on`, `description`, and `amount` |
| Boundary | Point where outside data enters your program | Validate before calculations |
| Fictional fixture | Safe sample data made for tests | Practice without real bank records |

## 💻 Code Example

```python
from __future__ import annotations

import csv
from io import StringIO

REQUIRED_COLUMNS = {"posted_on", "description", "amount"}


def read_statement_preview(csv_text: str) -> list[dict[str, str]]:
    reader = csv.DictReader(StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("statement CSV must include a header row")

    missing = REQUIRED_COLUMNS.difference(reader.fieldnames)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"statement CSV is missing required columns: {names}")

    rows: list[dict[str, str]] = []
    for line_number, row in enumerate(reader, start=2):
        description = (row.get("description") or "").strip()
        amount = (row.get("amount") or "").strip()
        if not description or not amount:
            raise ValueError(f"line {line_number}: description and amount are required")
        rows.append(
            {
                "line_number": str(line_number),
                "posted_on": (row.get("posted_on") or "").strip(),
                "description_preview": description[:24],
                "amount": amount,
            }
        )
    return rows


sample = """posted_on,description,amount
2026-05-01,Fictional paycheck,1500.00
2026-05-02,Fictional grocery shop,-82.45
"""

if __name__ == "__main__":
    for preview in read_statement_preview(sample):
        print(preview)
```

This first import only previews data. It does not reconcile, summarize, or make decisions yet. That separation keeps the boundary easy to inspect.

## ⚠️ Common Mistakes

- Treating CSV headers as optional.
- Mixing import, matching, and report generation in one long function.
- Using real bank exports while learning.
- Assuming every exported amount uses the same sign convention.
- Printing full descriptions when a short preview is enough.

## 💡 Reminder

Validate the file shape before validating the money. A missing column makes every later calculation suspicious.

## 🧼 Clean-Code Lens

- Keep required columns in a named constant.
- Return structured rows instead of formatted strings.
- Include row numbers in errors.
- Trim input values at the boundary.
- Keep examples fictional and local.

## 🧪 Practice Tasks

1. Add a required `reference` column and update the missing-column error.
2. Reject rows where `posted_on` is blank.
3. Limit `description_preview` to 12 characters.
4. Add a small test for a CSV with no header row.
5. Write one paragraph explaining why CSV imports are not trusted just because they came from a spreadsheet.

## ✅ Knowledge Check

1. Why does the program check headers before reading rows?
2. What is the benefit of reporting the CSV line number?
3. Why does the preview shorten descriptions?
4. What makes a fictional fixture safer than a real bank export?
5. Why should import logic stay separate from reconciliation logic?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: schema, required fields, later calculations
END

CHECK 2
BEGIN
  CONSIDER: user repair, audit trail, exact location
END

CHECK 3
BEGIN
  CONSIDER: privacy, minimization, report purpose
END

CHECK 4
BEGIN
  CONSIDER: no personal data, repeatable tests, safe sharing
END

CHECK 5
BEGIN
  CONSIDER: small functions, easier tests, clearer boundaries
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `io` documentation](https://docs.python.org/3.14/library/io.html)
- [Consumer Financial Protection Bureau bank accounts resources](https://www.consumerfinance.gov/consumer-tools/bank-accounts/)

## 🧭 Takeaways

- CSV files are convenient but not automatically trustworthy.
- Header checks protect every later finance calculation.
- Privacy-aware previews are better than dumping raw descriptions.
- A good import boundary makes reconciliation easier to test.

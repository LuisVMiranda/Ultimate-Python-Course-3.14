# Loading CSVs And Defining A Data Contract

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Load CSV text into a pandas DataFrame.
- Define required columns for a small ML dataset.
- Validate missing columns with clear errors.
- Inspect raw values before type conversion.
- Explain why CSV boundaries need security and privacy care.

## 🧠 Layman Explanation

A CSV file is like a simple spreadsheet saved as text. That simplicity is useful, but it also means the file does not fully protect you from misspelled headers, reordered columns, blank values, or values that look numeric but are actually text.

> Key mental model: a data contract is a checklist that says what a file must contain before your code trusts it.

When you load data for ML, do not assume the export is correct. Check it.

## 🌍 Why This Matters

ML projects often depend on exports from another team: support systems, payment systems, CRM tools, analytics tools, or manual spreadsheets. A small schema change can quietly break features. A missing label can make evaluation impossible. A new private column can create privacy risk if it is copied into model artifacts.

A lightweight data contract catches these problems near the file boundary.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| CSV | Text table format | Move tabular data between tools |
| Required columns | Fields the project needs | Fail early when exports drift |
| Optional columns | Useful but not mandatory fields | Keep loader flexible |
| Data contract | Expected shape and meaning | Document assumptions |
| Boundary validation | Checks at load time | Avoid trusting broken input |

## 💻 Code Example

```python
from io import StringIO

import pandas as pd


REQUIRED_COLUMNS = {
    "ticket_id",
    "category",
    "message_words",
    "account_age_days",
    "was_escalated",
}


def load_ticket_csv(csv_text: str) -> pd.DataFrame:
    frame = pd.read_csv(StringIO(csv_text))
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise ValueError(f"CSV is missing required columns: {missing_list}")
    return frame


csv_text = """ticket_id,category,message_words,account_age_days,was_escalated
T-1001,billing,84,120,false
T-1002,technical,240,14,true
T-1003,billing,35,460,false
"""

tickets = load_ticket_csv(csv_text)

print(tickets)
print(tickets.dtypes)
```

This loader checks headers before any feature engineering starts. Later lessons will add dtype, missing-value, and split checks.

## 🔐 CSV Boundary Safety

| Risk | Example | Safer Habit |
|---|---|---|
| Missing columns | `was_escalated` removed | Validate required headers |
| Header typo | `account_age_day` | Fail with a clear error |
| Private fields | `customer_email` included | Exclude from feature list |
| Formula injection | Spreadsheet formula-like text | Treat exports as data, not commands |
| Silent type drift | `"unknown"` in numeric column | Inspect before conversion |

## ⚠️ Common Mistakes

- Loading a CSV and immediately training a model.
- Assuming column order is stable forever.
- Allowing private columns to pass into exported feature tables.
- Catching every loading error and continuing with partial data.
- Writing error messages that expose sensitive row values.

## 💡 Reminder

Data loading is an input boundary. Validate it like you would validate a web request or command-line argument.

## 🧼 Clean-Code Lens

- Keep required-column names in one constant.
- Return a DataFrame only after basic validation passes.
- Raise specific, readable errors for contract failures.
- Avoid logging full raw rows when data may be sensitive.
- Keep loading separate from cleaning and feature creation.

## 🧪 Practice Tasks

1. Add `created_at` as a required column and watch the loader reject the current CSV.
2. Add an optional `channel` column and inspect its values when present.
3. Write a short contract note that explains every required column.
4. Add a check that rejects empty CSV files.
5. Explain how a private `customer_email` column should be handled.

## ✅ Knowledge Check

1. Why is a CSV file an input boundary?
2. What does a required-column check protect against?
3. Why should code avoid relying only on column order?
4. What is dangerous about continuing after a missing label column?
5. Why should raw row values be handled carefully in error messages?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: REQUIRED_COLUMNS, created_at, ValueError
END

TASK 2
BEGIN
  CONSIDER: if "channel" in columns, unique values, optional behavior
END

TASK 3
BEGIN
  CONSIDER: column name, meaning, type expectation, privacy status
END

TASK 4
BEGIN
  CONSIDER: frame.empty, row count, clear failure
END

TASK 5
BEGIN
  CONSIDER: exclude, hash only if justified, privacy review, no model feature
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `io` documentation](https://docs.python.org/3.14/library/io.html)
- [pandas `read_csv` API reference](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)
- [pandas IO tools](https://pandas.pydata.org/docs/user_guide/io.html)

## 🧭 Takeaways

- CSV loading should start with contract validation.
- Required columns make export drift visible.
- Private columns need deliberate exclusion or governance.
- Loading, cleaning, and feature creation should remain separate steps.


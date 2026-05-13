# DataFrames As Inspectable Datasets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a pandas DataFrame in everyday language.
- Inspect rows, columns, indexes, and dtypes before transforming data.
- Separate raw dataset review from cleanup decisions.
- Build a small DataFrame from realistic support-ticket records.
- Identify privacy and trust risks in tabular AI/ML data.

## 🧠 Layman Explanation

A pandas DataFrame is like a spreadsheet that Python can reason about. Each row is one record, each column is one kind of information, and the column labels help you avoid guessing what each value means.

> Key mental model: a DataFrame is not just a table of values; it is a table plus labels, types, and assumptions that must be inspected.

In AI/ML work, pandas often sits between raw files and model training. It helps you inspect messy data before turning it into numeric arrays or model-ready features.

## 🌍 Why This Matters

Real datasets rarely arrive as perfect NumPy arrays. They arrive as CSV exports, support tickets, customer records, finance logs, sensor readings, or spreadsheet-like tables. Before a model can learn, a developer must understand what each column means, whether values are missing, whether categories are consistent, and whether sensitive information should be excluded.

Professional ML teams do not clean data blindly. They inspect, document, and then transform.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| DataFrame | A labeled table | Inspect and transform rows and columns |
| Series | One labeled column | Analyze a feature or label |
| Index | Row labels | Track row identity without treating it as a feature |
| dtype | Column storage type | Spot numbers stored as text or missing values |
| Shape | Row and column count | Confirm expected dataset size |

## 💻 Code Example

```python
import pandas as pd


def build_ticket_frame() -> pd.DataFrame:
    records = [
        {
            "ticket_id": "T-1001",
            "category": "billing",
            "message_words": 84,
            "account_age_days": 120,
            "was_escalated": False,
        },
        {
            "ticket_id": "T-1002",
            "category": "technical",
            "message_words": 240,
            "account_age_days": 14,
            "was_escalated": True,
        },
        {
            "ticket_id": "T-1003",
            "category": "billing",
            "message_words": 35,
            "account_age_days": 460,
            "was_escalated": False,
        },
    ]
    return pd.DataFrame.from_records(records)


tickets = build_ticket_frame()

print("Rows and columns:", tickets.shape)
print("Columns:", list(tickets.columns))
print("Dtypes:")
print(tickets.dtypes)
print("Preview:")
print(tickets.head())
```

This code does not train anything. It starts with inspection. That habit protects every later modeling decision.

## 🔍 What To Inspect First

| Inspection | Question It Answers | Risk If Skipped |
|---|---|---|
| `shape` | How many rows and columns exist? | Silent row loss |
| `columns` | What fields are available? | Wrong feature assumptions |
| `dtypes` | How values are represented? | Numeric bugs and broken comparisons |
| `head()` | What do example rows look like? | Cleaning the wrong problem |
| Missing counts | Which fields are incomplete? | Biased or brittle training data |

## ⚠️ Common Mistakes

- Treating a DataFrame like a magic model input instead of an inspectable table.
- Using `ticket_id`, email, or customer name as a feature without privacy review.
- Assuming a column is numeric because it looks numeric in a spreadsheet.
- Cleaning data before recording what was wrong.
- Confusing the row index with a meaningful business identifier.

## 💡 Reminder

Inspect first, transform second, train much later.

## 🧼 Clean-Code Lens

- Put dataset creation or loading in a small function.
- Use clear column names that describe business meaning.
- Keep identifiers separate from model features.
- Print or log structural checks in development reports.
- Avoid changing the raw DataFrame before you understand it.

## 🧪 Practice Tasks

1. Add a `priority` column with values such as `low`, `normal`, and `urgent`.
2. Print only the `category` and `was_escalated` columns.
3. Explain why `ticket_id` should usually not become a model feature.
4. Add one row with a missing `message_words` value and inspect the dtype change.
5. Write a short data review note with row count, column count, and two risks.

## ✅ Knowledge Check

1. What is a DataFrame in plain language?
2. Why should you inspect `dtypes` before cleaning or modeling?
3. What is the difference between a row index and a business identifier?
4. Why is raw dataset inspection part of AI/ML engineering?
5. Which columns in the example are likely features, and which are identifiers or labels?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: new key in each record, category-like text, inspect unique values
END

TASK 2
BEGIN
  CONSIDER: tickets[["category", "was_escalated"]], selected view
END

TASK 3
BEGIN
  CONSIDER: identifier, privacy, memorization, no general pattern
END

TASK 4
BEGIN
  CONSIDER: None or pd.NA, dtype inspection, missing count
END

TASK 5
BEGIN
  CONSIDER: shape, columns, identifiers, missing values, label meaning
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [pandas documentation](https://pandas.pydata.org/docs/)
- [pandas intro to data structures](https://pandas.pydata.org/docs/user_guide/dsintro.html)
- [pandas 10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html)

## 🧭 Takeaways

- A DataFrame is a labeled, inspectable table.
- AI/ML data work begins with structural review.
- Identifiers, labels, and features have different responsibilities.
- Good inspection habits prevent expensive model mistakes later.


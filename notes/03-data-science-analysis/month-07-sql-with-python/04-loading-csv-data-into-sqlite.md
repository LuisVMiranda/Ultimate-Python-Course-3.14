# Loading CSV Data Into SQLite

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Import CSV rows into an SQLite table with Python.
- Validate headers and required values before inserting.
- Use transactions so partial imports do not quietly become trusted data.
- Return an import summary that can be reviewed and tested.
- Protect private fields while preparing data for analysis.

## 🧠 Layman Explanation

Loading a CSV into a database is like receiving boxes at a warehouse. You do not throw every box onto the shelf immediately. You check the label, reject broken items, count what arrived, and record what was accepted.

A professional import function does the same thing for data. It checks the headers, validates each row, inserts clean rows, and reports what happened.

> Key mental model: an import is a gate, not a pipe.

## 🌍 Why This Matters

Real analysis projects often start with CSV exports from support tools, CRMs, payment systems, spreadsheets, or survey platforms. Loading those files into SQLite makes repeatable queries easier, but it also creates risk. A bad import can duplicate rows, mix time periods, expose private fields, or create a report from half-loaded data.

This lesson imports synthetic customer-plan rows. It models the same checks you would use before loading private operational data.

## 📚 Concept Walkthrough

| Import Step | Purpose | Failure To Avoid |
|---|---|---|
| Header check | Confirm expected columns exist | Loading the wrong file shape |
| Row validation | Reject impossible values | Negative revenue or blank region |
| Transaction | Keep all-or-nothing behavior | Half-loaded reports |
| Summary | Make the import reviewable | Silent data changes |
| Privacy filter | Store only needed fields | Excess personal data in analysis DB |

You can either reject the entire file on the first bad row or collect row-level errors and import only valid rows. For beginner database work, all-or-nothing imports are easier to reason about.

## 💻 Code Example

```python
from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass
from pathlib import Path


REQUIRED_HEADERS = {"customer_id", "company_name", "region", "plan", "monthly_value"}


@dataclass(frozen=True)
class ImportSummary:
    inserted_rows: int
    source_name: str
    table_name: str


def prepare_customer_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            company_name TEXT NOT NULL,
            region TEXT NOT NULL,
            plan TEXT NOT NULL,
            monthly_value REAL NOT NULL CHECK (monthly_value >= 0)
        )
        """
    )


def parse_customer_row(row: dict[str, str]) -> tuple[int, str, str, str, float]:
    customer_id = int(row["customer_id"])
    company_name = row["company_name"].strip()
    region = row["region"].strip()
    plan = row["plan"].strip()
    monthly_value = float(row["monthly_value"])

    if customer_id <= 0:
        raise ValueError("customer_id must be positive.")
    if not company_name or not region or not plan:
        raise ValueError("company_name, region, and plan are required.")
    if monthly_value < 0:
        raise ValueError("monthly_value cannot be negative.")

    return customer_id, company_name, region, plan, monthly_value


def import_customers_csv(database_path: Path, csv_path: Path) -> ImportSummary:
    with csv_path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("CSV file is missing headers.")
        missing = REQUIRED_HEADERS.difference(reader.fieldnames)
        if missing:
            raise ValueError(f"CSV file is missing required headers: {sorted(missing)}")

        parsed_rows = [parse_customer_row(row) for row in reader]

    with sqlite3.connect(database_path) as connection:
        prepare_customer_table(connection)
        connection.executemany(
            """
            INSERT INTO customers
                (customer_id, company_name, region, plan, monthly_value)
            VALUES (?, ?, ?, ?, ?)
            """,
            parsed_rows,
        )

    return ImportSummary(
        inserted_rows=len(parsed_rows),
        source_name=csv_path.name,
        table_name="customers",
    )
```

This import parses the full CSV before inserting. That keeps validation errors from creating a half-loaded table. For very large files, you may stream in batches, but then you need stronger checkpoint and rollback planning.

## 🔎 Import Strategy Comparison

| Strategy | Good For | Tradeoff |
|---|---|---|
| All-or-nothing | Beginner projects and small files | One bad row blocks the import |
| Skip bad rows | Operational pipelines | Requires clear error reports |
| Batch import | Large datasets | More complex restart behavior |
| Temporary staging table | Messy external exports | Adds schema and cleanup work |

## ⚠️ Common Mistakes

- Trusting CSV headers without checking them.
- Inserting rows before validating values.
- Loading emails, names, notes, or private fields that the analysis does not need.
- Running the same import twice without thinking about duplicates.
- Reporting "loaded successfully" without a row count.

## 💡 Reminder

An import summary is part of the analysis evidence. It tells reviewers what entered the database and from where.

## 🧼 Clean-Code Lens

- Keep parsing separate from database insertion.
- Return a small summary object instead of only printing.
- Use `newline=""` when reading CSV files with Python's `csv` module.
- Keep transaction scope clear and short.
- Treat source files as untrusted input even when they come from a coworker.

## 🧪 Practice Tasks

1. Add a duplicate-row policy: reject, replace, or ignore.
2. Add an `imported_at` text column with a fixed run label.
3. Add a row count query after import.
4. Reject files with extra private columns such as `email`.
5. Write a short note explaining when batch imports become necessary.

## ✅ Knowledge Check

1. Why should headers be checked before reading the rows as trusted data?
2. What problem does a transaction help prevent?
3. Why does the example parse rows before inserting?
4. Why can loading unnecessary private columns be risky?
5. What should an import summary include?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: expected shape, all-or-nothing, validation first, privacy, evidence
  WATCH: silent partial import, duplicate load
END

PRACTICE
BEGIN
  ADD: duplicate policy, run label, count query, private-column rejection, batch tradeoff
  KEEP: clear import summary
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `sqlite3` transaction control](https://docs.python.org/3.14/library/sqlite3.html#transaction-control)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- CSV imports should validate structure and values before writing to the database.
- Transactions protect reports from half-loaded data.
- Import summaries make analysis work easier to audit.

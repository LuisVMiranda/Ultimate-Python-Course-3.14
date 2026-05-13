# Database Thinking And SQLite Foundations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a database, table, row, column, and key in everyday language.
- Create a small SQLite database from Python.
- Insert rows and query them with `sqlite3`.
- Understand why commits, constraints, and connection closing matter.
- Identify privacy and correctness risks when analysis data moves into a database.

## 🧠 Layman Explanation

A spreadsheet is like one sheet of paper. A database is more like a filing cabinet with labeled drawers. Each drawer has a clear structure, and the labels help you find related records without copying the same information everywhere.

For example, a customer support team may keep customers in one table and tickets in another. A ticket row can point to a customer by ID. That way, the analyst does not have to repeat the customer's name, plan, and region on every ticket row.

> Key mental model: a database stores facts in structured places so you can ask repeatable questions later.

## 🌍 Why This Matters

Many analyst jobs involve data that lives in databases, not only CSV files. Product events, sales records, finance transactions, support tickets, inventory movements, and survey results often sit behind SQL queries. Even when a company later uses PostgreSQL, BigQuery, Snowflake, or another system, SQLite is a practical learning tool because it ships with Python and lets you practice the same habits locally.

This lesson uses synthetic support account data. The rows are public-safe, but the design habits matter for real records: use stable IDs, avoid unnecessary personal data, validate before inserting, and keep analysis questions separate from database setup.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Database | A structured container for tables | Keep related analysis data together |
| Table | A named collection of similar rows | Store customers, tickets, orders, or events |
| Row | One record | One customer, one ticket, one payment |
| Column | One field in every row | `region`, `plan`, `opened_tickets` |
| Primary key | The table's stable row ID | Link rows without using names or emails |
| Constraint | A rule the database enforces | Prevent blank names or duplicate IDs |

SQLite is a lightweight database engine. Python's `sqlite3` module follows the DB-API style used by many Python database libraries, so the mental model transfers well.

## 💻 Code Example

```python
from __future__ import annotations

import sqlite3
from pathlib import Path


def create_customer_database(database_path: Path) -> None:
    with sqlite3.connect(database_path) as connection:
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
        connection.executemany(
            """
            INSERT OR REPLACE INTO customers
                (customer_id, company_name, region, plan, monthly_value)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Northwind Support", "North", "Starter", 49.0),
                (2, "Blue River Clinic", "South", "Pro", 129.0),
                (3, "Cedar Foods", "West", "Pro", 129.0),
                (4, "Atlas Logistics", "East", "Enterprise", 399.0),
            ],
        )


def list_customers_by_value(database_path: Path) -> list[tuple[str, str, float]]:
    with sqlite3.connect(database_path) as connection:
        rows = connection.execute(
            """
            SELECT company_name, plan, monthly_value
            FROM customers
            ORDER BY monthly_value DESC, company_name
            """
        ).fetchall()
    return [(str(name), str(plan), float(value)) for name, plan, value in rows]


if __name__ == "__main__":
    db_path = Path("support_accounts.db")
    create_customer_database(db_path)
    for company_name, plan, monthly_value in list_customers_by_value(db_path):
        print(f"{company_name}: {plan} at ${monthly_value:.2f}/month")
```

The `with sqlite3.connect(...) as connection` block handles transaction commit or rollback for the operations inside it. Closing still happens when the connection object is cleaned up, but in larger programs you should keep connection ownership explicit and short-lived.

## 🧱 Database Design Habits

| Habit | Why It Helps | Beginner Trap |
|---|---|---|
| Use IDs | Names can change or repeat | Joining on company name |
| Add `NOT NULL` where required | Bad rows fail early | Discovering blanks during reporting |
| Add simple checks | Prevent impossible values | Negative revenue in a dashboard |
| Keep setup in a function | Makes tests easier | Creating tables randomly in scripts |
| Store only needed fields | Reduces privacy exposure | Copying emails into every table |

## ⚠️ Common Mistakes

- Treating SQLite like a spreadsheet with no rules.
- Forgetting to commit changes before expecting another connection to see them.
- Using names, emails, or descriptions as row identifiers.
- Storing private fields that the analysis does not need.
- Hiding schema creation inside unrelated reporting code.

## 💡 Reminder

Design the table around the question and the rules of the data, not around the first CSV file you happen to receive.

## 🧼 Clean-Code Lens

- Keep database setup, inserts, queries, and formatting in separate functions.
- Use `Path` objects for database locations.
- Use constraints for rules the database can enforce.
- Keep synthetic teaching data free of real people, emails, secrets, and customer IDs.
- Prefer clear SQL formatting so a reviewer can read the query.

## 🧪 Practice Tasks

1. Add a `created_month` column and insert values like `"2026-01"`.
2. Add a `CHECK` constraint that rejects blank plan names.
3. Write a query that lists only `Pro` customers.
4. Add a function that returns the total monthly value.
5. Explain why `customer_id` is safer than `company_name` for joins.

## ✅ Knowledge Check

1. What is the difference between a database and a table?
2. Why is a primary key useful for analysis?
3. What does `NOT NULL` protect against?
4. Why should private fields be limited in an analysis database?
5. Why should schema creation stay separate from report formatting?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: container, structured rows, stable IDs, constraints, privacy, separation
  WATCH: joining on names, unneeded personal data
END

PRACTICE
BEGIN
  ADD: column, check rule, filtered SELECT, SUM query, key explanation
  KEEP: synthetic data, readable SQL
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)

## 🧭 Takeaways

- SQLite is a practical local database for learning SQL with Python.
- Tables need structure, constraints, and stable keys.
- Good database habits protect both correctness and privacy.

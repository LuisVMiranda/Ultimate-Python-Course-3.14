# Relational Data And SQLite For Web Apps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a relational database gives a web app that a flat file does not.
- Create a small SQLite table for task records.
- Insert and read rows with Python's `sqlite3` module.
- Use placeholders and explicit commits instead of unsafe string-built SQL.

## 🧠 Layman Explanation

A JSON file is like one notebook page. It can work for a small list, but everyone has to rewrite the page carefully. A relational database is more like a set of labeled filing drawers with rules: each drawer has columns, each row is one record, and the database can find, sort, and protect records more reliably.

> Key mental model: a database is not just storage; it is storage plus rules, queries, and transaction boundaries.

## 🌍 Why This Matters

Most real web applications remember things: accounts, tasks, orders, messages, permissions, sessions, invoices, audit logs, and settings. Files can teach persistence, but databases teach the habits expected in backend work: constraints, transactions, indexes, migrations, and safe query parameters.

SQLite is a good learning database because it ships with Python through `sqlite3` in normal CPython builds. It is lightweight, file-based, and useful for local tools, prototypes, tests, small dashboards, and embedded applications. Later production systems may use PostgreSQL or another server database, but the mental model starts here.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Table | A named collection of rows | `tasks` stores every task. |
| Row | One stored record | One task with title, status, and timestamps. |
| Column | One named field in each row | `title`, `status`, `created_at`. |
| Primary key | Stable row identifier | `id` lets routes update one task. |
| Transaction | A group of changes saved together | Insert task and related log, or save neither. |
| Placeholder | Safe slot for a Python value | Prevents SQL injection from user input. |

## 💻 Code Example

This example creates a database file, creates a `tasks` table, inserts one task, and reads it back. It uses placeholders for values and closes the connection with `contextlib.closing()`.

```python
from contextlib import closing
from pathlib import Path
import sqlite3


def initialize_database(database_path: Path) -> None:
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('todo', 'doing', 'done')),
                created_at TEXT NOT NULL
            )
            """
        )
        connection.commit()


def add_task(database_path: Path, title: str, created_at: str) -> int:
    clean_title = title.strip()
    if not clean_title:
        raise ValueError("Task title is required.")

    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (title, status, created_at)
            VALUES (?, ?, ?)
            """,
            (clean_title, "todo", created_at),
        )
        connection.commit()
        return int(cursor.lastrowid)


def list_tasks(database_path: Path) -> list[tuple[int, str, str]]:
    with closing(sqlite3.connect(database_path)) as connection:
        rows = connection.execute(
            """
            SELECT id, title, status
            FROM tasks
            ORDER BY id
            """
        ).fetchall()
    return [(int(row[0]), str(row[1]), str(row[2])) for row in rows]


database = Path("tasks.db")
initialize_database(database)
task_id = add_task(database, "Prepare migration plan", "2026-05-01T09:00:00")
print(task_id)
print(list_tasks(database))
```

Notice the shape: validation happens before storage, SQL values are passed separately, and commits are explicit. Those habits scale beyond SQLite.

## ⚠️ Common Mistakes

- Building SQL with f-strings, such as `f"WHERE title = '{title}'"`.
- Forgetting `commit()` after inserts, updates, or deletes.
- Opening a new database connection in every tiny helper without a clear boundary.
- Treating SQLite as "not real" and skipping constraints.
- Returning raw database tuples all the way into route handlers.
- Saving unvalidated form data and hoping the database catches every problem.

## 💡 Reminder

Use the database to enforce important rules, but still validate user input before you try to save it.

## 🧼 Clean-Code Lens

- Keep SQL statements readable with triple-quoted strings.
- Use placeholders for every value that comes from Python.
- Put database setup in one function.
- Keep route handlers focused on requests and responses, not table details.
- Convert rows into named Python objects before business logic grows.

## 🧪 Practice Tasks

1. Add a `description TEXT NOT NULL DEFAULT ''` column to the `tasks` table.
2. Write `get_task(database_path, task_id)` that returns one task or `None`.
3. Add validation that rejects titles longer than 120 characters.
4. Try inserting an invalid status and observe which exception is raised.
5. Explain where this database file should live for a local learning app.

## ✅ Knowledge Check

1. What does SQLite provide beyond a plain JSON file?
2. Why should user values be passed through placeholders?
3. Why does an insert need a commit?
4. What does a primary key give a web route?
5. Which layer should validate a blank task title first?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: tables, queries, constraints, transactions
END

QUESTION 2
BEGIN
  WATCH: SQL injection, escaping rules, parameter binding
END

QUESTION 3
BEGIN
  CONSIDER: transaction, durable save, rollback if not committed
END

QUESTION 4
BEGIN
  USE: stable identifier, detail page, update, delete
END

QUESTION 5
BEGIN
  ORDER: parse request, validate input, call repository, handle database result
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)
- [PEP 249: Python Database API Specification 2.0](https://peps.python.org/pep-0249/)

## 🧭 Takeaways

- A database stores records with queryable structure and rules.
- SQLite is a practical bridge from file storage to professional database habits.
- Placeholders and explicit transaction boundaries are baseline web safety.
- Validation belongs before storage, and constraints provide a second line of defense.

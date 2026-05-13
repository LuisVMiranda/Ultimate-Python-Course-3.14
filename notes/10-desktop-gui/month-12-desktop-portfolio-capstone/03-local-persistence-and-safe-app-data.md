# Local Persistence And Safe App Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a desktop capstone needs explicit local data rules.
- Save validated records with SQLite and parameterized queries.
- Keep database setup repeatable.
- Test persistence using temporary local databases.
- Avoid storing private or surprise data in a portfolio project.

## 🧠 Layman Explanation

Persistence means the app remembers information after it closes. For this capstone, SQLite is a good fit because it stores data in one local file and does not require a server.

The important professional habit is not just "use a database." It is choosing where that database lives, what it stores, how it is created, and how the app avoids saving anything the user did not expect.

> Key mental model: a local database is still user data, so treat it as deliberately as a cloud database.

## 🌍 Why This Matters

A reviewer wants to see that you understand data boundaries. A desktop app that silently writes files into hidden folders, stores real names, or builds SQL strings with user text is not portfolio-ready.

| Concern | Safe Capstone Choice |
|---|---|
| Location | Use an explicit workspace or user-selected app-data path |
| Schema | Create tables with clear columns and constraints |
| Queries | Use parameter placeholders |
| Tests | Use temporary databases |
| Privacy | Use fictional records and document what is stored |

## 📚 Concept Walkthrough

SQLite keeps the capstone lightweight, but you still need a repository layer.

| Repository Method | Purpose |
|---|---|
| `initialize()` | Creates the table if missing |
| `add_case()` | Saves one validated record |
| `list_cases()` | Loads displayable records |
| `count_by_status()` | Produces portfolio-friendly summaries |

## 💻 Code Example: SQLite Repository

Save this as `case_repository.py`.

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sqlite3
import tempfile


@dataclass(frozen=True)
class ServiceCase:
    title: str
    priority: str
    status: str
    note: str = ""


class CaseRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def connect(self) -> sqlite3.Connection:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        connection = self.connect()
        try:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS service_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL,
                    note TEXT NOT NULL
                )
                """
            )
            connection.commit()
        finally:
            connection.close()

    def add_case(self, case: ServiceCase) -> int:
        connection = self.connect()
        try:
            cursor = connection.execute(
                """
                INSERT INTO service_cases (title, priority, status, note)
                VALUES (?, ?, ?, ?)
                """,
                (case.title, case.priority, case.status, case.note),
            )
            connection.commit()
            return int(cursor.lastrowid)
        finally:
            connection.close()

    def list_cases(self) -> list[ServiceCase]:
        connection = self.connect()
        try:
            rows = connection.execute(
                """
                SELECT title, priority, status, note
                FROM service_cases
                ORDER BY id
                """
            ).fetchall()
        finally:
            connection.close()
        return [
            ServiceCase(
                title=row["title"],
                priority=row["priority"],
                status=row["status"],
                note=row["note"],
            )
            for row in rows
        ]

    def count_by_status(self) -> dict[str, int]:
        connection = self.connect()
        try:
            rows = connection.execute(
                """
                SELECT status, COUNT(*) AS total
                FROM service_cases
                GROUP BY status
                """
            ).fetchall()
        finally:
            connection.close()
        return {row["status"]: int(row["total"]) for row in rows}


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        repository = CaseRepository(Path(temporary) / "cases.db")
        repository.initialize()
        repository.add_case(ServiceCase("Printer offline", "High", "Open", "Fictional case"))
        repository.add_case(ServiceCase("Replace keyboard", "Low", "Resolved", "Fictional case"))
        print(repository.list_cases())
        print(repository.count_by_status())


if __name__ == "__main__":
    main()
```

The repository receives already validated records. That keeps the example focused: validation belongs to the model, and persistence belongs to the repository.

## ⚠️ Common Mistakes

- Building SQL with f-strings or string concatenation.
- Mixing `tkinter.Entry` reads directly into SQL calls.
- Using one hidden default data location without documenting it.
- Testing against the real database used by a manual demo.
- Saving real customer information in a public portfolio repository.

## 💡 Reminder

SQLite is lightweight, not casual. Use it with the same respect you would give any user data store.

## 🧼 Clean-Code Lens

- Use `Path` for filesystem locations.
- Create parent folders intentionally.
- Use parameterized queries for every user-derived value.
- Keep schema setup repeatable.
- Use temporary databases in tests and demos.

## 🧪 Practice Tasks

1. Add a `created_at` text column and decide where its value should be created.
2. Add a repository method that returns only open cases.
3. Write a summary function that reports `Open`, `Waiting`, and `Resolved` counts.
4. Explain why test databases should be separate from demo databases.
5. Describe what privacy note should appear in the capstone README.

## ✅ Knowledge Check

1. Why does `add_case()` use `?` placeholders?
2. What does `row_factory = sqlite3.Row` make easier?
3. Why should `initialize()` be safe to run more than once?
4. Why is a local path still a privacy concern?
5. Which layer should decide whether a title is blank?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: schema column
  QUERY: WHERE status = ?
  TEST: temporary database
  DOCUMENT: fictional data only, explicit path
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: parameterized SQL, named rows, idempotent setup, local privacy, model validation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: sqlite3](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [SQLite documentation: SQL syntax](https://www.sqlite.org/lang.html)

## 🧭 Takeaways

- Local persistence needs explicit boundaries.
- Repositories keep SQL out of GUI callbacks.
- Parameterized queries are required for user-derived values.
- Temporary databases make storage behavior testable.

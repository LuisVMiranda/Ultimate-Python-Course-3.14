# Schema Design, Constraints, And Migrations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small relational schema for projects and tasks.
- Use constraints to protect required fields and allowed values.
- Explain why schema changes need migrations.
- Write repeatable migration functions for a local SQLite app.

## 🧠 Layman Explanation

A schema is the database's floor plan. It says which rooms exist, what belongs in each room, and which doors connect them. A migration is a recorded renovation. Instead of quietly changing the building by hand, you keep a step-by-step note that every copy of the app can run.

> Key mental model: schema changes are code changes, so they need history, review, and repeatability.

## 🌍 Why This Matters

Web apps change. A task app might start with only a title, then add status, due dates, projects, archive flags, and audit timestamps. If every developer or user changes the database manually, bugs appear quickly. Migrations make those changes explicit.

Constraints also matter because they keep bad data from becoming normal data. Validation in Python gives friendly messages. Database constraints protect the data when a bug, script, or future route forgets a rule.

## 📚 Concept Walkthrough

| Design Choice | Why It Exists | Example |
|---|---|---|
| `NOT NULL` | Required value | A task needs a title. |
| `CHECK` | Allowed set or rule | Status must be `todo`, `doing`, or `done`. |
| Foreign key | Relationship between tables | A task belongs to a project. |
| Migration number | Ordered schema change | Version `2` adds `due_date`. |
| Idempotent setup | Safe to run more than once | `CREATE TABLE IF NOT EXISTS`. |

## 💻 Code Example

This migration runner stores applied versions in a `schema_migrations` table. It keeps the example small while teaching the shape used by larger tools.

```python
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
import sqlite3


Migration = Callable[[sqlite3.Connection], None]


def migration_001_create_projects_and_tasks(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute(
        """
        CREATE TABLE projects (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY,
            project_id INTEGER NOT NULL REFERENCES projects(id),
            title TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('todo', 'doing', 'done')),
            created_at TEXT NOT NULL
        )
        """
    )


def migration_002_add_due_date(connection: sqlite3.Connection) -> None:
    connection.execute("ALTER TABLE tasks ADD COLUMN due_date TEXT NOT NULL DEFAULT ''")


MIGRATIONS: list[tuple[int, Migration]] = [
    (1, migration_001_create_projects_and_tasks),
    (2, migration_002_add_due_date),
]


def ensure_migration_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version INTEGER PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def applied_versions(connection: sqlite3.Connection) -> set[int]:
    rows = connection.execute("SELECT version FROM schema_migrations").fetchall()
    return {int(row[0]) for row in rows}


def run_migrations(database_path: Path) -> None:
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        ensure_migration_table(connection)
        completed = applied_versions(connection)

        for version, migration in MIGRATIONS:
            if version in completed:
                continue
            with connection:
                migration(connection)
                connection.execute(
                    "INSERT INTO schema_migrations (version) VALUES (?)",
                    (version,),
                )


run_migrations(Path("tasks.db"))
```

In a larger project, migration files are usually separate. The beginner lesson keeps them in one module so the control flow stays visible.

## ⚠️ Common Mistakes

- Editing an existing migration after it has already been shared.
- Adding a required column without a default for existing rows.
- Forgetting to enable foreign-key checks in SQLite connections.
- Treating `CREATE TABLE IF NOT EXISTS` as a complete migration strategy.
- Relying only on Python validation and leaving important database rules unenforced.
- Running migrations from a web request instead of startup or deployment setup.

## 💡 Reminder

Create a new migration for a new database change; do not silently rewrite history after users may already have the old version.

## 🧼 Clean-Code Lens

- Give migration functions clear versioned names.
- Keep each migration focused on one schema change.
- Record applied versions inside the database.
- Make startup fail loudly if a migration fails.
- Keep risky data migrations small and backed up.

## 🧪 Practice Tasks

1. Add a third migration that creates a `task_events` table.
2. Explain why `due_date` uses `DEFAULT ''` in the example.
3. Add a `CHECK` constraint for task priority in a new table design.
4. Write a paragraph describing when you would back up a database before migrating.
5. Sketch how the app startup should call `run_migrations()`.

## ✅ Knowledge Check

1. What problem does a migration solve?
2. Why should a database still have constraints if Python validates input?
3. Why can adding a `NOT NULL` column break an existing database?
4. What does the `schema_migrations` table track?
5. Why should migration failures be visible rather than ignored?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: repeatable schema change, shared history, deployment
END

QUESTION 2
BEGIN
  USE: defense in depth, future code paths, data integrity
END

QUESTION 3
BEGIN
  WATCH: old rows, missing value, required column
END

QUESTION 4
BEGIN
  TRACK: version number, applied migration, skip completed steps
END

QUESTION 5
BEGIN
  CONSIDER: corrupt state, partial setup, fast feedback
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [SQLite foreign key documentation](https://www.sqlite.org/foreignkeys.html)
- [SQLite `ALTER TABLE` documentation](https://www.sqlite.org/lang_altertable.html)
- [Python 3.14 `collections.abc` documentation](https://docs.python.org/3.14/library/collections.abc.html)

## 🧭 Takeaways

- Schemas describe the rules and relationships in stored data.
- Migrations make schema changes repeatable and reviewable.
- Constraints protect data even when application code changes later.
- Small local apps should still practice professional migration habits.

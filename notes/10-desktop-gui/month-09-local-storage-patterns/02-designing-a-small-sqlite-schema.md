# 02 - Designing a Small SQLite Schema

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a database schema is in everyday language.
- Design one SQLite table for a small desktop utility.
- Use constraints for required fields and allowed values.
- Create a database file with `sqlite3`.
- Avoid unsafe string-built SQL for user values.

## 🧠 Layman Explanation

A schema is the shape of your database. If the database is a filing cabinet, the schema is the form printed on every folder: title, status, priority, created date, and notes. Without a form, every folder looks different and searching becomes painful.

For a beginner desktop app, one good table is often enough. The goal is not to design a giant enterprise database. The goal is to give your app a predictable place to save records.

> Mental model: a schema is a promise about what every saved record must look like.

## 🌍 Why This Matters

Desktop utilities often start as a list on screen. Then a user asks for search, saved status, reminders, categories, or history. If the saved data has no shape, every feature becomes harder.

SQLite can help by enforcing basic rules. For example, a task title can be required, a status can be limited to known values, and every row can receive a unique id.

## 📚 Concept Walkthrough

| Schema Part | Plain Meaning | Desktop Example |
|---|---|---|
| Table | A named collection of similar records | `tasks` |
| Column | One field stored for each record | `title`, `status`, `priority` |
| Primary key | Stable row identity | `id` |
| Constraint | Rule the database enforces | `title` cannot be blank |
| Index | Helper structure for faster lookup | search by `status` |

Keep beginner schemas explicit. Do not hide important data in a catch-all `details` blob unless the app really treats it as free-form text.

## 💻 Code Example: Create a Task Database

```python
import sqlite3
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    status TEXT NOT NULL CHECK (status IN ('open', 'done')),
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5),
    notes TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
"""


def initialize_database(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as connection:
        connection.executescript(SCHEMA)


def table_exists(database_path: Path, table_name: str) -> bool:
    with sqlite3.connect(database_path) as connection:
        row = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
            (table_name,),
        ).fetchone()
    return row is not None


def main() -> None:
    database_path = Path(".generated-desktop-storage") / "tasks.sqlite3"
    initialize_database(database_path)
    print(f"Created schema: {table_exists(database_path, 'tasks')}")


if __name__ == "__main__":
    main()
```

The SQL text that creates the schema is fixed by the program. User values do not get pasted into the schema string. Later, when users search or save tasks, their values should be passed with placeholders.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Storing every field as optional text | Bad rows enter the database | Use `NOT NULL` and focused checks |
| Letting any status value through | UI filters become inconsistent | Use a known set such as `open` and `done` |
| Reusing titles as identity | Titles can change or repeat | Use a numeric primary key |
| Building SQL with f-strings for values | SQL injection risk | Use placeholders |
| Creating databases in random folders | Hard to support and test | Pass an explicit `Path` |

## 💡 Reminder

A small schema should make invalid states harder to save, not just easier to display.

## 🧼 Clean-Code Lens

- Name tables and columns for the user's domain.
- Keep schema creation in one function.
- Keep database paths explicit and testable.
- Use constraints for rules that must always hold.
- Use indexes only when a real query needs them.

## 🧪 Practice Tasks

1. Add a `category` column with a default value of `general`.
2. Add a rule that priority must stay between `1` and `5`.
3. Explain why `id` is better than `title` as the primary key.
4. Write a schema for a local reading-list app.
5. Decide which reading-list column would be useful to index.

## ✅ Knowledge Check

1. What is a schema?
2. Why should a desktop app use constraints?
3. What does `CREATE TABLE IF NOT EXISTS` protect against?
4. Why does the example use `?` when checking `sqlite_master`?
5. Why should the database path be passed into the function?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: TEXT NOT NULL, DEFAULT 'general', known values if needed
END

TASK 2
BEGIN
  CONSIDER: CHECK, BETWEEN, reject impossible priority
END

TASK 3
BEGIN
  CONSIDER: uniqueness, edits, duplicate titles, stable identity
END

TASK 4
BEGIN
  CONSIDER: title, author, status, rating, notes
END

TASK 5
BEGIN
  CONSIDER: status, author, category, common search path
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: database shape, data quality, rerun safety, placeholders, testable storage
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [SQLite CREATE TABLE documentation](https://www.sqlite.org/lang_createtable.html)
- [SQLite CREATE INDEX documentation](https://www.sqlite.org/lang_createindex.html)

## 🧭 Takeaways

- A schema defines the shape of saved records.
- Small desktop schemas still deserve clear constraints.
- Use stable ids instead of editable display text as identity.
- Use explicit paths so tests and demos stay predictable.
- User values belong in placeholders, not pasted into SQL strings.

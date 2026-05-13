# 04 - Loading, Searching, and Refreshing UI Views

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between stored data and displayed rows.
- Search SQLite records without string-building SQL.
- Convert repository results into display rows.
- Refresh a `ttk.Treeview` from repository data.
- Avoid blocking or leaking private details through UI messages.

## 🧠 Layman Explanation

The database is the storage room. The table on screen is the display counter. When the user searches, the app should ask the storage room for a filtered list, then rebuild the display counter from that list.

Do not treat the on-screen table as the real database. It is only a view of the current results.

> Mental model: refresh the view from the source of truth; do not let the view become the source of truth.

## 🌍 Why This Matters

Desktop users expect saved records to appear quickly and predictably. If a task is added, edited, or marked done, the visible table should match storage. If search text changes, the table should show the matching records without corrupting the database.

This lesson keeps the code small enough to read. In larger apps, slow queries should be measured and may need background work, but the same boundary still applies: repository returns records, GUI displays records.

## 📚 Concept Walkthrough

| UI Need | Repository Responsibility | GUI Responsibility |
|---|---|---|
| Load all rows | Return ordered records | Clear and refill table |
| Search by text | Bind search value safely | Read field and request results |
| Filter by status | Validate status filter | Keep selected filter visible |
| Show status | Return count or result | Display short safe message |
| Mark done | Update database row | Refresh after success |

The GUI should not build SQL with search text. Search text is user input, and user input belongs in placeholders.

## 💻 Code Example: Search Results for a Treeview

```python
import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    status: str
    priority: int


def initialize(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('open', 'done')),
            priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5)
        )
        """
    )


def add_task(connection: sqlite3.Connection, title: str, status: str, priority: int) -> None:
    connection.execute(
        "INSERT INTO tasks(title, status, priority) VALUES (?, ?, ?)",
        (title.strip(), status, priority),
    )
    connection.commit()


def search_tasks(connection: sqlite3.Connection, search_text: str, status: str | None = None) -> list[Task]:
    pattern = f"%{search_text.strip()}%"
    if status is None:
        rows = connection.execute(
            """
            SELECT id, title, status, priority
            FROM tasks
            WHERE title LIKE ?
            ORDER BY priority DESC, id
            """,
            (pattern,),
        ).fetchall()
    else:
        rows = connection.execute(
            """
            SELECT id, title, status, priority
            FROM tasks
            WHERE title LIKE ? AND status = ?
            ORDER BY priority DESC, id
            """,
            (pattern, status),
        ).fetchall()
    return [Task(*row) for row in rows]


def to_display_rows(tasks: list[Task]) -> list[tuple[str, str, str, str]]:
    return [(str(task.id), task.title, task.status, str(task.priority)) for task in tasks]


def main() -> None:
    with sqlite3.connect(":memory:") as connection:
        initialize(connection)
        add_task(connection, "Review invoice export", "open", 4)
        add_task(connection, "Archive done requests", "done", 2)
        rows = to_display_rows(search_tasks(connection, "review", "open"))
        for row in rows:
            print(" | ".join(row))


if __name__ == "__main__":
    main()
```

In a real Tkinter screen, `to_display_rows()` would feed a `ttk.Treeview`. Because it returns plain tuples, the transformation remains easy to test without opening a window.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Editing only the Treeview row | Storage stays stale | Update repository, then refresh |
| Building `LIKE '%text%'` with f-strings | Search text can break SQL | Bind the pattern as a parameter |
| Showing raw database errors to users | Private paths or internals leak | Show short safe messages |
| Running slow queries inside tight key events | UI may stutter | Debounce or search on explicit action |
| Keeping duplicate state lists everywhere | Rows drift apart | Treat database as source of truth |

## 💡 Reminder

The screen is a view. The database is the durable record.

## 🧼 Clean-Code Lens

- Convert database records to display rows in a pure helper.
- Keep search filters explicit and validated.
- Refresh after successful writes.
- Keep user-facing status messages short and non-sensitive.
- Avoid repeated full refreshes for very large datasets until measurement says it is acceptable.

## 🧪 Practice Tasks

1. Add a status filter that accepts `open`, `done`, or `None`.
2. Add a function that returns a safe status message like `3 records shown`.
3. Explain why `LIKE ?` still needs the `%` pattern built outside SQL.
4. Sketch how a `Refresh` button would call `search_tasks()`.
5. Decide when a desktop app should search on typing versus a Search button.

## ✅ Knowledge Check

1. Why should the Treeview not be treated as the source of truth?
2. What makes search text security-sensitive?
3. Why is `to_display_rows()` useful for testing?
4. What should happen after a successful database update?
5. What performance risk can appear with large local tables?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: allowed statuses, None branch, ValueError for unknown
END

TASK 2
BEGIN
  CONSIDER: len(rows), no titles, no file path, concise message
END

TASK 3
BEGIN
  CONSIDER: wildcard pattern, bound value, SQL stays fixed
END

TASK 4
BEGIN
  CONSIDER: read fields, repository search, clear table, insert rows
END

TASK 5
BEGIN
  CONSIDER: table size, responsiveness, user intent, debounce
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: durable storage, user input, pure transformation, refresh, query cost
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [SQLite SELECT documentation](https://www.sqlite.org/lang_select.html)

## 🧭 Takeaways

- Stored records and displayed rows are different layers.
- Search values must be bound as parameters.
- Pure display helpers make GUI-adjacent logic testable.
- Refresh the view after storage changes.
- Large local datasets need responsiveness decisions, not guesswork.

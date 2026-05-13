# 03 - Repository Classes, Queries, and Transactions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a repository class does for a desktop app.
- Insert and list SQLite rows through focused methods.
- Use parameterized SQL for user-provided values.
- Use transactions so related changes succeed or fail together.
- Keep database logic separate from Tkinter callbacks.

## 🧠 Layman Explanation

A repository is a small service object that knows how to talk to storage. The GUI should ask for useful actions like "add this task" or "list open tasks." It should not scatter raw SQL across button handlers.

That separation keeps your app easier to test. You can test the repository with a database file or in-memory database before you ever open a window.

> Mental model: the repository is the storage desk clerk; the GUI asks for business actions, not drawer numbers.

## 🌍 Why This Matters

Professional desktop apps survive change better when the storage layer is not tangled with widgets. If a `Save` button directly builds SQL, then validation, status messages, tests, and future migrations all become harder.

Repositories also give you a natural place to handle transactions. A transaction means a group of database changes is treated as one unit. If something fails, the database should not be left half-updated.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Repository | Class that owns storage operations | `TaskRepository.add_task()` |
| Query | SQL request for data | `SELECT ... WHERE status = ?` |
| Parameter | Value safely bound to SQL | `(status,)` |
| Transaction | All-or-nothing unit of work | Save record and audit note together |
| Row mapping | Convert database rows to app objects | `Task(...)` |

The repository should return plain Python objects or simple tuples. It should not return Tkinter widgets or reach into the screen.

## 💻 Code Example: A Focused Repository

```python
import sqlite3
from dataclasses import dataclass


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    status TEXT NOT NULL CHECK (status IN ('open', 'done')),
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5)
);
"""


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    status: str
    priority: int


class TaskRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(SCHEMA)

    def add_task(self, title: str, priority: int = 3) -> int:
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("title is required")
        if priority < 1 or priority > 5:
            raise ValueError("priority must be between 1 and 5")
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title, status, priority) VALUES (?, 'open', ?)",
                (cleaned_title, priority),
            )
        return int(cursor.lastrowid)

    def set_status(self, task_id: int, status: str) -> None:
        if status not in {"open", "done"}:
            raise ValueError("status must be open or done")
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET status = ? WHERE id = ?",
                (status, task_id),
            )
        if cursor.rowcount != 1:
            raise LookupError("task not found")

    def list_tasks(self, status: str | None = None) -> list[Task]:
        if status is None:
            rows = self.connection.execute(
                "SELECT id, title, status, priority FROM tasks ORDER BY priority DESC, id"
            ).fetchall()
        else:
            rows = self.connection.execute(
                "SELECT id, title, status, priority FROM tasks WHERE status = ? ORDER BY priority DESC, id",
                (status,),
            ).fetchall()
        return [Task(*row) for row in rows]


def main() -> None:
    with sqlite3.connect(":memory:") as connection:
        repository = TaskRepository(connection)
        task_id = repository.add_task("Review local backup workflow", priority=4)
        repository.set_status(task_id, "done")
        for task in repository.list_tasks():
            print(f"{task.id}: {task.title} [{task.status}]")


if __name__ == "__main__":
    main()
```

The `with self.connection:` block commits if the operation succeeds and rolls back if an exception is raised. This is a practical default for small repository methods.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| SQL inside every callback | Hard to test and change | Centralize storage in a repository |
| Returning raw rows everywhere | UI learns too much about schema | Map rows to app objects |
| Ignoring `rowcount` after update | Missing records look like success | Raise a clear error |
| Concatenating search text into SQL | Injection and quoting bugs | Use placeholders |
| Sharing one connection across threads casually | Race and locking risk | Keep storage on one path or serialize access |

## 💡 Reminder

The GUI should know what the user asked for. The repository should know how that request becomes SQL.

## 🧼 Clean-Code Lens

- Keep repository method names action-oriented.
- Validate user-facing values before SQL.
- Use placeholders for every user-provided value.
- Return dataclasses or simple records.
- Keep transactions small and predictable.

## 🧪 Practice Tasks

1. Add a `delete_task(task_id)` repository method.
2. Make `list_tasks()` reject unknown status filters.
3. Add a `count_by_status()` method.
4. Explain when `LookupError` is clearer than silently doing nothing.
5. Describe how a GUI button should call `add_task()` without knowing SQL.

## ✅ Knowledge Check

1. What problem does a repository class solve?
2. Why should button callbacks avoid raw SQL?
3. What does a transaction protect?
4. Why does `set_status()` check `rowcount`?
5. What race-condition risk appears if multiple threads use one connection carelessly?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: DELETE WHERE id = ?, transaction, rowcount, LookupError
END

TASK 2
BEGIN
  CONSIDER: allowed set, ValueError, None means all
END

TASK 3
BEGIN
  CONSIDER: GROUP BY status, dictionary result, default zero
END

TASK 4
BEGIN
  CONSIDER: user trust, missing id, status message, test expectation
END

TASK 5
BEGIN
  CONSIDER: collect fields, validate, repository.add_task, refresh view
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: separation, testability, all-or-nothing, missing record, serialized access
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [SQLite transaction documentation](https://www.sqlite.org/lang_transaction.html)
- [SQLite SELECT documentation](https://www.sqlite.org/lang_select.html)

## 🧭 Takeaways

- Repository classes keep storage logic out of GUI code.
- Parameterized queries protect user-provided values.
- Transactions keep database changes coherent.
- Dataclasses make row data easier to pass around.
- SQLite access should stay predictable when threading enters the app.

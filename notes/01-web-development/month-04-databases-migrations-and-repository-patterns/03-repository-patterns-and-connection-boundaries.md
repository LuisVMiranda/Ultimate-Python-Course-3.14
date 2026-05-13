# Repository Patterns And Connection Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the repository pattern in plain language.
- Keep SQL out of route handlers.
- Convert database rows into small Python data objects.
- Manage database connections at a clear boundary.

## 🧠 Layman Explanation

A repository is a storage desk. The route handler should not wander through every filing cabinet itself. It should ask the desk for "all open tasks" or "create this task" and let the desk know how the database is organized.

> Key mental model: routes speak web language; repositories speak storage language.

## 🌍 Why This Matters

As soon as SQL appears in every handler, the app becomes hard to test and hard to change. A repository gives your code one place to review query safety, transaction behavior, row conversion, and storage errors.

This does not mean adding a giant abstraction. A beginner-friendly repository can be one small class or a few functions. The point is responsibility, not ceremony.

## 📚 Concept Walkthrough

| Layer | Main Job | Should Avoid |
|---|---|---|
| Route handler | Parse request, validate input, choose response | Raw SQL details |
| Service function | Coordinate business workflow | HTTP-specific objects |
| Repository | Read and write stored records | HTML rendering |
| Database connection | Execute SQL in transactions | Being hidden as a global |

## 💻 Code Example

This example uses `sqlite3.Row` so rows can be read by column name. The repository returns a `Task` dataclass instead of leaking database row objects.

```python
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    status: str


class TaskRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._database_path, autocommit=False)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_task(self, title: str) -> Task:
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task title is required.")

        with closing(self._connect()) as connection:
            cursor = connection.execute(
                """
                INSERT INTO tasks (title, status, created_at)
                VALUES (?, 'todo', CURRENT_TIMESTAMP)
                """,
                (clean_title,),
            )
            connection.commit()
            task_id = int(cursor.lastrowid)

        task = self.get_task(task_id)
        if task is None:
            raise RuntimeError("Task was created but could not be loaded.")
        return task

    def get_task(self, task_id: int) -> Task | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                """
                SELECT id, title, status
                FROM tasks
                WHERE id = ?
                """,
                (task_id,),
            ).fetchone()

        if row is None:
            return None
        return Task(id=int(row["id"]), title=str(row["title"]), status=str(row["status"]))


def create_task_handler(fields: dict[str, str], repository: TaskRepository) -> str:
    title = fields.get("title", "")
    task = repository.create_task(title)
    return f"Created task #{task.id}"
```

The handler is intentionally tiny. Real handlers still need status codes and templates, but they should not need to know how `SELECT` is written.

## ⚠️ Common Mistakes

- Putting SQL directly in every route handler.
- Creating one global connection and sharing it across unrelated tests or threads.
- Returning `sqlite3.Row` objects to templates.
- Catching every database exception and pretending the request succeeded.
- Mixing validation, SQL, and HTML rendering in one function.
- Adding a repository before deciding what behavior it should protect.

## 💡 Reminder

The repository boundary should make behavior easier to test and review; if it hides everything behind vague names, it is too abstract.

## 🧼 Clean-Code Lens

- Name repository methods after use cases: `create_task`, `list_open_tasks`, `mark_done`.
- Keep SQL close to the repository method that owns it.
- Return dataclasses or simple value objects.
- Inject the repository into handlers during tests.
- Treat connection lifetime as a deliberate design choice.

## 🧪 Practice Tasks

1. Add `list_tasks()` to the repository and return `list[Task]`.
2. Add `mark_done(task_id)` that updates only one row.
3. Change the handler to catch `ValueError` and return a validation error response.
4. Write a fake repository for a handler test.
5. Explain why a repository should not render HTML.

## ✅ Knowledge Check

1. What is the main purpose of a repository?
2. Why should route handlers avoid raw SQL?
3. What is the benefit of converting rows into dataclasses?
4. Why is a global database connection risky?
5. When is a repository abstraction too complicated?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  ANSWER_WITH: storage boundary, query ownership, testability
END

QUESTION 2
BEGIN
  CONSIDER: separation of concerns, review safety, refactoring
END

QUESTION 3
BEGIN
  USE: named fields, stable contract, no sqlite leak
END

QUESTION 4
BEGIN
  WATCH: tests, concurrency, stale state, hidden side effects
END

QUESTION 5
BEGIN
  CHECK: vague methods, extra layers, no simpler testing
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3.Row` documentation](https://docs.python.org/3.14/library/sqlite3.html#sqlite3.Row)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `contextlib` documentation](https://docs.python.org/3.14/library/contextlib.html)

## 🧭 Takeaways

- Repositories keep storage logic out of web handlers.
- Small abstractions are enough when they protect real boundaries.
- Dataclasses make database results easier to understand and test.
- Connection lifetime should be explicit, especially in tests and web code.

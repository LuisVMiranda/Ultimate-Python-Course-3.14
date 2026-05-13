# Testing Database-Backed Routes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test route behavior against an isolated SQLite database.
- Run migrations before database-backed tests.
- Assert both HTTP-like responses and stored data.
- Use temporary files instead of a learner's real local database.

## 🧠 Layman Explanation

Testing a database route is like checking both the receipt and the cash register. The response might say "task created," but the test also needs to check whether the task was actually saved correctly.

> Key mental model: a database-backed test should verify the visible response and the durable side effect.

## 🌍 Why This Matters

Database bugs are expensive because they can silently damage stored information. A route can return the right page while saving the wrong status, skipping a constraint, or writing to the wrong database. Temporary test databases let you practice real storage behavior without risking real learner data.

This is also where earlier lessons come together: request parsing, validation, repositories, migrations, and rendering can be tested as separate pieces and as a small workflow.

## 📚 Concept Walkthrough

| Test Focus | What It Proves | Example Assertion |
|---|---|---|
| Migration test | Schema exists | `tasks` table can be queried. |
| Repository test | Storage behavior | Created task can be loaded. |
| Route test | Request-to-response flow | Valid post redirects. |
| Validation test | Bad input is rejected | Blank title does not create a row. |
| Rendering test | Stored text is escaped | `<script>` is not raw HTML. |

## 💻 Code Example

This example keeps the route and repository small so the test shape is clear.

```python
import tempfile
import unittest
from contextlib import closing
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    body: str
    headers: dict[str, str]


def run_migrations(database_path: Path) -> None:
    with closing(sqlite3.connect(database_path, autocommit=False)) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('todo', 'doing', 'done'))
            )
            """
        )
        connection.commit()


class TaskRepository:
    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path

    def create(self, title: str) -> int:
        clean_title = title.strip()
        if not clean_title:
            raise ValueError("Task title is required.")
        with closing(sqlite3.connect(self._database_path, autocommit=False)) as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (title, status) VALUES (?, 'todo')",
                (clean_title,),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def count(self) -> int:
        with closing(sqlite3.connect(self._database_path)) as connection:
            row = connection.execute("SELECT COUNT(*) FROM tasks").fetchone()
        return int(row[0])


def create_task_handler(fields: dict[str, str], repository: TaskRepository) -> Response:
    try:
        task_id = repository.create(fields.get("title", ""))
    except ValueError as error:
        return Response(HTTPStatus.BAD_REQUEST, str(error), {})
    return Response(HTTPStatus.SEE_OTHER, "", {"Location": f"/tasks/{task_id}"})


class CreateTaskRouteTests(unittest.TestCase):
    def test_valid_task_is_saved_and_redirects(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "test.db"
            run_migrations(database_path)
            repository = TaskRepository(database_path)

            response = create_task_handler({"title": "Write repository tests"}, repository)

            self.assertEqual(response.status, HTTPStatus.SEE_OTHER)
            self.assertEqual(repository.count(), 1)
            self.assertEqual(response.headers["Location"], "/tasks/1")

    def test_blank_title_is_rejected_without_insert(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "test.db"
            run_migrations(database_path)
            repository = TaskRepository(database_path)

            response = create_task_handler({"title": "   "}, repository)

            self.assertEqual(response.status, HTTPStatus.BAD_REQUEST)
            self.assertEqual(repository.count(), 0)


if __name__ == "__main__":
    unittest.main()
```

These are not browser tests. They are fast route workflow tests. A later smoke check can still open the app in a browser.

## ⚠️ Common Mistakes

- Testing with the same database used during manual practice.
- Running tests without migrations and accidentally depending on an old local file.
- Asserting only the response body and not the stored row.
- Making tests depend on execution order.
- Leaving connections open, which can lock SQLite files on Windows.
- Swallowing database exceptions in the handler and returning success.

## 💡 Reminder

Every database-backed route test should make clear which database it uses and what side effect it expects.

## 🧼 Clean-Code Lens

- Use `TemporaryDirectory()` for file-based SQLite tests.
- Run migrations in test setup.
- Assert response status, headers, and database state.
- Keep one main behavior per test.
- Close connections promptly so tests are reliable on Windows.

## 🧪 Practice Tasks

1. Add a test that creates two tasks and checks the count.
2. Add a repository method to list stored titles and assert the exact title.
3. Add a route test for an invalid status update.
4. Write a migration test that confirms the `tasks` table exists.
5. Explain which behavior still deserves a manual browser smoke test.

## ✅ Knowledge Check

1. Why should tests use temporary databases?
2. Why should migrations run before route tests?
3. What are the two sides of a database-backed route assertion?
4. Why can open SQLite connections cause test problems on Windows?
5. What is the difference between a route workflow test and a browser smoke test?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  USE: isolation, cleanup, no real data damage
END

QUESTION 2
BEGIN
  CONSIDER: known schema, repeatable setup, no hidden local state
END

QUESTION 3
BEGIN
  CHECK: response contract, database side effect
END

QUESTION 4
BEGIN
  WATCH: file locks, unclosed connection, cleanup failure
END

QUESTION 5
BEGIN
  COMPARE: function-level workflow, real browser/server integration
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `sqlite3` transaction control](https://docs.python.org/3.14/library/sqlite3.html#transaction-control)

## 🧭 Takeaways

- Database-backed tests should verify responses and stored data.
- Temporary databases keep tests safe and repeatable.
- Migrations are part of the test setup, not an optional manual step.
- Closing connections is part of correctness, especially for reliable local testing.

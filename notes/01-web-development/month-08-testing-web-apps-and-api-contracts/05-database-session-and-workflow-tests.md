# Database, Session, and Workflow Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test database-backed handlers with temporary SQLite databases.
- Test session-dependent behavior without real cookies.
- Verify multi-step web workflows.
- Keep tests isolated from production state.
- Identify when a test has become too broad.

## 🧠 Layman Explanation

A workflow test checks a short story instead of one sentence. For example: a user logs in, creates an issue, lists issues, and sees the new issue. You still keep the story controlled so it does not depend on a real production database or a real browser.

> Key mental model: workflow tests prove important steps work together, while still using disposable state.

Temporary databases and fake sessions let you test real persistence behavior safely.

## 🌍 Why This Matters

Many web bugs appear between parts: validation succeeds but the database write fails, a session is accepted for the wrong user, or a list endpoint does not show the record that was just created.

Professional teams use a mix of isolated handler tests and workflow tests. The goal is confidence without making every test slow and fragile.

## 📚 Concept Walkthrough

| Workflow Piece | Test Concern | Safe Technique |
|---|---|---|
| Database | Writes and reads use the expected schema. | Temporary SQLite database. |
| Session | User identity is required and correct. | Fake session dictionary. |
| Repository | SQL stays behind a clear boundary. | Create fresh repository per test. |
| Multi-step flow | Steps connect correctly. | Call handlers in order. |
| Cleanup | Test state disappears. | `tempfile.NamedTemporaryFile` plus explicit delete. |

Do not use your development database for tests. A test suite should be able to run repeatedly without risking real records.

## 💻 Code Example

This example tests a create-and-list workflow with a temporary database.

```python
from dataclasses import dataclass
from http import HTTPStatus
import contextlib
import sqlite3
import tempfile
from pathlib import Path
import unittest


@dataclass
class IssueRepository:
    database_path: Path

    def initialize(self) -> None:
        with contextlib.closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS issues (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        owner_id INTEGER NOT NULL,
                        title TEXT NOT NULL
                    )
                    """
                )

    def create_issue(self, owner_id: int, title: str) -> int:
        with contextlib.closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO issues (owner_id, title) VALUES (?, ?)",
                    (owner_id, title),
                )
                return int(cursor.lastrowid)

    def list_titles(self, owner_id: int) -> list[str]:
        with contextlib.closing(sqlite3.connect(self.database_path)) as connection:
            rows = connection.execute(
                "SELECT title FROM issues WHERE owner_id = ? ORDER BY id",
                (owner_id,),
            ).fetchall()
        return [str(row[0]) for row in rows]


def create_issue_handler(repo: IssueRepository, session: dict[str, int], title: str) -> tuple[HTTPStatus, dict[str, object]]:
    user_id = session.get("user_id")
    if user_id is None:
        return HTTPStatus.UNAUTHORIZED, {"error": {"code": "login_required"}}
    clean_title = title.strip()
    if not clean_title:
        return HTTPStatus.UNPROCESSABLE_CONTENT, {"error": {"code": "validation_error"}}
    issue_id = repo.create_issue(user_id, clean_title)
    return HTTPStatus.CREATED, {"data": {"id": issue_id, "title": clean_title}}


def list_issues_handler(repo: IssueRepository, session: dict[str, int]) -> tuple[HTTPStatus, dict[str, object]]:
    user_id = session.get("user_id")
    if user_id is None:
        return HTTPStatus.UNAUTHORIZED, {"error": {"code": "login_required"}}
    return HTTPStatus.OK, {"data": repo.list_titles(user_id)}


def temporary_database_path() -> Path:
    temporary_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    temporary_file.close()
    return Path(temporary_file.name)


class WorkflowTests(unittest.TestCase):
    def test_logged_in_user_can_create_and_list_issue(self) -> None:
        database_path = temporary_database_path()
        try:
            repo = IssueRepository(database_path)
            repo.initialize()
            session = {"user_id": 7}

            create_status, create_payload = create_issue_handler(repo, session, "Write API contract tests")
            list_status, list_payload = list_issues_handler(repo, session)

            self.assertEqual(create_status, HTTPStatus.CREATED)
            self.assertEqual(create_payload["data"]["title"], "Write API contract tests")
            self.assertEqual(list_status, HTTPStatus.OK)
            self.assertEqual(list_payload["data"], ["Write API contract tests"])
        finally:
            database_path.unlink(missing_ok=True)

    def test_anonymous_user_cannot_create_issue(self) -> None:
        database_path = temporary_database_path()
        try:
            repo = IssueRepository(database_path)
            repo.initialize()

            status, payload = create_issue_handler(repo, {}, "Hidden write")

            self.assertEqual(status, HTTPStatus.UNAUTHORIZED)
            self.assertEqual(payload["error"]["code"], "login_required")
            self.assertEqual(repo.list_titles(7), [])
        finally:
            database_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
```

The test uses real SQLite behavior, but the database file is temporary, closed, and removed after each test.

## ⚠️ Common Mistakes

- Running tests against a development or production database.
- Sharing one database file across unrelated tests.
- Forgetting that SQLite connections need to be closed before deleting temporary database files.
- Testing sessions only with valid users.
- Combining too many workflows into one large test.
- Forgetting to assert that unauthorized actions did not change state.

## 💡 Reminder

Workflow tests should tell one important story with disposable state.

## 🧼 Clean-Code Lens

- Keep SQL inside repository methods.
- Use parameterized SQL in examples and tests.
- Close SQLite connections explicitly when temporary files must be cleaned up.
- Create fresh temporary database files for each workflow test.
- Assert both response and stored state.
- Test anonymous, wrong-user, and valid-user sessions.

## 🧪 Practice Tasks

1. Add a workflow test for two different users.
2. Add a test that blank titles do not create rows.
3. Add a test that list order is stable.
4. Add a fake session helper for logged-in users.
5. Split an oversized workflow test into two clearer tests.

## ✅ Knowledge Check

1. Why should tests use temporary databases?
2. What should an unauthorized workflow test assert besides the status code?
3. Why is parameterized SQL still important in test examples?
4. When is a workflow test too broad?
5. What is the benefit of testing create and list together once?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: user isolation, no row on invalid input, ORDER BY, fake session, one story per test
  WATCH: shared database, unclosed connection, state-changing unauthorized request, string-built SQL
END

KNOWLEDGE CHECK
BEGIN
  USE: disposable state, no write happened, injection habit, many reasons to fail, connected behavior
END
```

## 🔗 Resources

- [Official Python `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python `contextlib` documentation](https://docs.python.org/3.14/library/contextlib.html)
- [Official Python `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Temporary database files make integration tests safer.
- Session tests must include missing and invalid identity cases.
- Workflow tests should prove important parts work together.
- Unauthorized requests should leave stored state unchanged.

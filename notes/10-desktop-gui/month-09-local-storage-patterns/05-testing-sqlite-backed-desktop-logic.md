# 05 - Testing SQLite-Backed Desktop Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why SQLite-backed logic needs tests outside the GUI.
- Create isolated test databases.
- Test inserts, filters, updates, and validation errors.
- Verify parameterized query behavior with realistic cases.
- Keep tests deterministic on headless machines.

## 🧠 Layman Explanation

Testing storage logic through button clicks is slow and fragile. It is better to test the part that actually decides what gets saved and loaded: validation functions and repository methods.

An isolated test database is a practice database that starts clean for each test. It lets you prove that saving, searching, and updating work without touching a real user's files.

> Mental model: test the engine on a bench before bolting it into the dashboard.

## 🌍 Why This Matters

Local databases hold user work. A broken update can mark the wrong task as done. A bad search can hide important records. An unsafe query can treat user text as SQL. Tests catch those mistakes before the app becomes a daily tool.

For this course, tests must run without opening Tkinter windows. That keeps examples useful in terminals, CI systems, and locked-down training environments.

## 📚 Concept Walkthrough

| Test Target | What To Prove | Example Assertion |
|---|---|---|
| Validation | Bad data is rejected early | blank title raises `ValueError` |
| Insert | Valid records get ids | id is an integer |
| Filter | Queries return expected rows | only `open` tasks shown |
| Update | Missing ids fail clearly | `LookupError` is raised |
| Injection attempt | Text stays text | database remains intact |

Use in-memory databases for fast repository tests when file behavior does not matter. Use explicit workspace-local files when you need to verify file paths, persistence after close, or backup behavior.

## 💻 Code Example: Repository Tests

```python
import sqlite3
import unittest


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    status TEXT NOT NULL CHECK (status IN ('open', 'done'))
);
"""


class TaskRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        self.connection.executescript(SCHEMA)

    def add_task(self, title: str) -> int:
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("title is required")
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title, status) VALUES (?, 'open')",
                (cleaned_title,),
            )
        return int(cursor.lastrowid)

    def mark_done(self, task_id: int) -> None:
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET status = 'done' WHERE id = ?",
                (task_id,),
            )
        if cursor.rowcount != 1:
            raise LookupError("task not found")

    def titles_for_status(self, status: str) -> list[str]:
        if status not in {"open", "done"}:
            raise ValueError("unknown status")
        rows = self.connection.execute(
            "SELECT title FROM tasks WHERE status = ? ORDER BY id",
            (status,),
        ).fetchall()
        return [row[0] for row in rows]


class TaskRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.repository = TaskRepository(self.connection)

    def tearDown(self) -> None:
        self.connection.close()

    def test_add_task_returns_id_and_lists_open_title(self) -> None:
        task_id = self.repository.add_task("Prepare desk audit")
        self.assertGreater(task_id, 0)
        self.assertEqual(self.repository.titles_for_status("open"), ["Prepare desk audit"])

    def test_blank_title_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.add_task("   ")

    def test_mark_done_moves_task_out_of_open_list(self) -> None:
        task_id = self.repository.add_task("Archive old export")
        self.repository.mark_done(task_id)
        self.assertEqual(self.repository.titles_for_status("open"), [])
        self.assertEqual(self.repository.titles_for_status("done"), ["Archive old export"])

    def test_missing_task_raises_lookup_error(self) -> None:
        with self.assertRaises(LookupError):
            self.repository.mark_done(999)

    def test_search_text_that_looks_like_sql_stays_data(self) -> None:
        tricky_title = "Review input '); DROP TABLE tasks; --"
        self.repository.add_task(tricky_title)
        self.assertEqual(self.repository.titles_for_status("open"), [tricky_title])


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

The last test is not a complete security audit. It proves an important habit: user text is bound as data, not pasted into SQL.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Testing only the GUI | Failures are hard to locate | Test validation and repository logic directly |
| Reusing one database across tests | Tests affect each other | Create a clean database in `setUp()` |
| Forgetting to close connections | Files can remain locked | Close in `tearDown()` or use context managers |
| Testing only happy paths | Data-loss bugs slip through | Test errors and edge cases |
| Using real personal data | Privacy risk | Use fictional records |

## 💡 Reminder

If a storage rule matters to the user, it deserves a test that does not need a window.

## 🧼 Clean-Code Lens

- Keep validation rules testable without SQLite.
- Keep repository tests focused on database behavior.
- Use `:memory:` for fast isolated tests when persistence is not under review.
- Use workspace-local files for persistence tests that need close and reopen.
- Close connections deliberately in tests.

## 🧪 Practice Tasks

1. Add a test for an unknown status filter.
2. Add a `delete_task()` method and test missing id behavior.
3. Add a file-based persistence test that closes and reopens a database.
4. Explain why the SQL-looking title should remain a title.
5. Write a test name for a priority validation rule.

## ✅ Knowledge Check

1. Why should storage tests avoid opening a GUI?
2. What does `setUp()` provide in this lesson?
3. Why should connections be closed in tests?
4. What does the SQL-looking title test demonstrate?
5. When would a file-based SQLite test be better than `:memory:`?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: ValueError, allowed status set, deterministic message
END

TASK 2
BEGIN
  CONSIDER: DELETE WHERE id = ?, rowcount, LookupError
END

TASK 3
BEGIN
  CONSIDER: explicit Path, close connection, reopen, query saved row
END

TASK 4
BEGIN
  CONSIDER: parameter binding, data not code, table remains
END

TASK 5
BEGIN
  CONSIDER: test_priority_below_one_is_rejected
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: headless, clean database, locks, placeholders, persistence after close
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [SQLite testing guidance](https://www.sqlite.org/testing.html)

## 🧭 Takeaways

- SQLite-backed desktop logic should be tested without a GUI.
- Isolated databases keep tests deterministic.
- Edge-case tests protect user trust.
- SQL-looking input should remain ordinary stored text.
- File-based tests are useful when persistence behavior matters.

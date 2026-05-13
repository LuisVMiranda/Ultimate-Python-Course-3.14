# 06 - SQLite-Backed Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small SQLite-backed desktop utility.
- Keep validation, repository logic, and Tkinter wiring separate.
- Store fictional local task records safely.
- Search and refresh displayed rows from the database.
- Run deterministic tests with `--test` and open the GUI only with `--show`.

## 🧠 Layman Explanation

This capstone is a local task utility for fictional workplace tasks. The app can save tasks, mark them done, search titles, and show a table. SQLite stores the data in one local file, and Tkinter displays the records when the GUI is explicitly launched.

The important part is the architecture. The database rules should work even when the window is closed. The GUI should be a clean shell around tested behavior.

> Mental model: the database keeps the truth, the repository protects the truth, and the GUI shows the truth.

## 🌍 Why This Matters

Many real desktop apps are local workflow tools: task lists, request trackers, inspection logs, small inventory utilities, and lab checklists. Employers care less about flashy windows than about whether the app keeps data correct, searchable, and recoverable.

This capstone uses fictional tasks only. It does not store secrets, connect to a network, or hide data in system folders. The demo uses a workspace-local generated folder so learners can inspect what the app creates.

## 📚 Capstone Architecture

| Layer | Responsibility | Example |
|---|---|---|
| Data model | Represent stored rows | `Task` |
| Validation | Reject unsafe or incomplete records | `validate_task_input()` |
| Repository | Own SQLite schema and queries | `TaskRepository` |
| View helpers | Convert tasks to table rows | `task_to_row()` |
| GUI | Collect inputs and refresh display | `TaskUtilityApp` |
| CLI | Choose demo, tests, or GUI | default, `--test`, `--show` |

## 💻 Code Example: Complete Capstone

Save this as `sqlite_task_utility.py`.

```python
import argparse
import sqlite3
import tkinter as tk
import unittest
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk


STATUSES = ("open", "done")
PRIORITIES = ("1", "2", "3", "4", "5")
DEFAULT_DATABASE = Path(".generated-desktop-storage") / "task-utility.sqlite3"


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    status TEXT NOT NULL CHECK (status IN ('open', 'done')),
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5),
    notes TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_title ON tasks(title);
"""


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    status: str
    priority: int
    notes: str = ""


@dataclass(frozen=True)
class TaskInput:
    title: str
    priority: int
    notes: str = ""


def validate_task_input(task_input: TaskInput) -> TaskInput:
    title = task_input.title.strip()
    notes = task_input.notes.strip()
    if not title:
        raise ValueError("Title is required.")
    if len(title) > 120:
        raise ValueError("Title must stay under 120 characters.")
    if task_input.priority < 1 or task_input.priority > 5:
        raise ValueError("Priority must be between 1 and 5.")
    if len(notes) > 500:
        raise ValueError("Notes must stay under 500 characters.")
    return TaskInput(title=title, priority=task_input.priority, notes=notes)


class TaskRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.database_path)
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(SCHEMA)

    def close(self) -> None:
        self.connection.close()

    def add_task(self, task_input: TaskInput) -> int:
        cleaned = validate_task_input(task_input)
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title, status, priority, notes) VALUES (?, 'open', ?, ?)",
                (cleaned.title, cleaned.priority, cleaned.notes),
            )
        return int(cursor.lastrowid)

    def mark_done(self, task_id: int) -> None:
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET status = 'done' WHERE id = ?",
                (task_id,),
            )
        if cursor.rowcount != 1:
            raise LookupError("Task was not found.")

    def list_tasks(self, search_text: str = "", status: str | None = None) -> list[Task]:
        if status is not None and status not in STATUSES:
            raise ValueError("Unknown status filter.")
        pattern = f"%{search_text.strip()}%"
        if status is None:
            rows = self.connection.execute(
                """
                SELECT id, title, status, priority, notes
                FROM tasks
                WHERE title LIKE ?
                ORDER BY status, priority DESC, id
                """,
                (pattern,),
            ).fetchall()
        else:
            rows = self.connection.execute(
                """
                SELECT id, title, status, priority, notes
                FROM tasks
                WHERE title LIKE ? AND status = ?
                ORDER BY priority DESC, id
                """,
                (pattern, status),
            ).fetchall()
        return [Task(*row) for row in rows]


def task_to_row(task: Task) -> tuple[str, str, str, str]:
    return (str(task.id), task.title, task.status, str(task.priority))


def summarize_tasks(tasks: list[Task]) -> str:
    open_count = sum(1 for task in tasks if task.status == "open")
    done_count = sum(1 for task in tasks if task.status == "done")
    return f"{len(tasks)} shown | {open_count} open | {done_count} done"


class TaskUtilityApp:
    def __init__(self, root: tk.Tk, repository: TaskRepository) -> None:
        self.root = root
        self.repository = repository
        self.title_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="3")
        self.search_var = tk.StringVar()
        self.status_filter_var = tk.StringVar(value="all")
        self.status_var = tk.StringVar(value="Ready.")
        self.selected_task_id: int | None = None

        root.title("SQLite Task Utility")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        self._build_form(root)
        self._build_table(root)
        self._bind_shortcuts()
        self.refresh()

    def _build_form(self, parent: tk.Tk) -> None:
        form = ttk.Frame(parent, padding=12)
        form.grid(row=0, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Title:").grid(row=0, column=0, sticky="e", padx=(0, 8), pady=4)
        self.title_entry = ttk.Entry(form, textvariable=self.title_var)
        self.title_entry.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Priority:").grid(row=0, column=2, sticky="e", padx=(8, 8), pady=4)
        ttk.Combobox(
            form,
            textvariable=self.priority_var,
            values=PRIORITIES,
            state="readonly",
            width=6,
        ).grid(row=0, column=3, sticky="w", pady=4)

        ttk.Label(form, text="Search:").grid(row=1, column=0, sticky="e", padx=(0, 8), pady=4)
        ttk.Entry(form, textvariable=self.search_var).grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Label(form, text="Status:").grid(row=1, column=2, sticky="e", padx=(8, 8), pady=4)
        ttk.Combobox(
            form,
            textvariable=self.status_filter_var,
            values=("all", "open", "done"),
            state="readonly",
            width=8,
        ).grid(row=1, column=3, sticky="w", pady=4)

        buttons = ttk.Frame(form)
        buttons.grid(row=2, column=0, columnspan=4, sticky="e", pady=(6, 0))
        ttk.Button(buttons, text="Add", command=self.add_task).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(buttons, text="Mark Done", command=self.mark_selected_done).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(buttons, text="Refresh", command=self.refresh).grid(row=0, column=2)

    def _build_table(self, parent: tk.Tk) -> None:
        table_frame = ttk.Frame(parent, padding=(12, 0, 12, 12))
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)

        columns = ("id", "title", "status", "priority")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        for column in columns:
            self.table.heading(column, text=column.title())
        self.table.column("id", width=60, anchor="e")
        self.table.column("title", width=320)
        self.table.column("status", width=90)
        self.table.column("priority", width=80, anchor="e")
        self.table.grid(row=0, column=0, sticky="nsew")
        self.table.bind("<<TreeviewSelect>>", self.remember_selection)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)

        ttk.Label(table_frame, textvariable=self.status_var).grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def _bind_shortcuts(self) -> None:
        self.root.bind_all("<Control-n>", lambda event: self.add_task())
        self.root.bind_all("<Control-r>", lambda event: self.refresh())

    def selected_status_filter(self) -> str | None:
        value = self.status_filter_var.get()
        return None if value == "all" else value

    def refresh(self) -> None:
        tasks = self.repository.list_tasks(
            search_text=self.search_var.get(),
            status=self.selected_status_filter(),
        )
        for item_id in self.table.get_children():
            self.table.delete(item_id)
        for task in tasks:
            self.table.insert("", "end", iid=str(task.id), values=task_to_row(task))
        self.status_var.set(summarize_tasks(tasks))

    def remember_selection(self, event: object | None = None) -> None:
        selected = self.table.selection()
        self.selected_task_id = int(selected[0]) if selected else None

    def add_task(self) -> None:
        try:
            task_id = self.repository.add_task(
                TaskInput(title=self.title_var.get(), priority=int(self.priority_var.get()))
            )
        except ValueError as error:
            self.status_var.set(str(error))
            self.title_entry.focus_set()
            return
        self.title_var.set("")
        self.status_var.set(f"Task {task_id} added.")
        self.refresh()

    def mark_selected_done(self) -> None:
        if self.selected_task_id is None:
            self.status_var.set("Select a task first.")
            return
        try:
            self.repository.mark_done(self.selected_task_id)
        except LookupError as error:
            self.status_var.set(str(error))
            return
        self.status_var.set("Task marked done.")
        self.refresh()

    def close(self) -> None:
        self.repository.close()
        self.root.destroy()


class TaskUtilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.database_path = Path(".verification-temp") / "month09-capstone-tests.sqlite3"
        if self.database_path.exists():
            self.database_path.unlink()
        self.repository = TaskRepository(self.database_path)

    def tearDown(self) -> None:
        self.repository.close()
        if self.database_path.exists():
            self.database_path.unlink()

    def test_add_task_stores_normalized_open_task(self) -> None:
        task_id = self.repository.add_task(TaskInput(" Review backup ", 4, " Local only "))
        task = self.repository.list_tasks()[0]
        self.assertEqual(task.id, task_id)
        self.assertEqual(task.title, "Review backup")
        self.assertEqual(task.status, "open")

    def test_blank_title_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.add_task(TaskInput("   ", 3))

    def test_priority_is_limited(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.add_task(TaskInput("Bad priority", 9))

    def test_mark_done_changes_status(self) -> None:
        task_id = self.repository.add_task(TaskInput("Archive request", 2))
        self.repository.mark_done(task_id)
        self.assertEqual(self.repository.list_tasks(status="done")[0].title, "Archive request")

    def test_search_text_that_looks_like_sql_stays_data(self) -> None:
        tricky_title = "Check title '); DROP TABLE tasks; --"
        self.repository.add_task(TaskInput(tricky_title, 3))
        self.assertEqual(self.repository.list_tasks(search_text="DROP")[0].title, tricky_title)

    def test_summary_counts_statuses(self) -> None:
        first_id = self.repository.add_task(TaskInput("Open task", 3))
        self.repository.add_task(TaskInput("Second task", 5))
        self.repository.mark_done(first_id)
        self.assertEqual(summarize_tasks(self.repository.list_tasks()), "2 shown | 1 open | 1 done")


def run_demo(database_path: Path) -> None:
    if database_path.exists():
        database_path.unlink()
    repository = TaskRepository(database_path)
    try:
        repository.add_task(TaskInput("Review fictional request queue", 4))
        repository.add_task(TaskInput("Prepare local backup checklist", 5))
        first_task = repository.list_tasks()[0]
        repository.mark_done(first_task.id)
        tasks = repository.list_tasks()
        print(summarize_tasks(tasks))
        for task in tasks:
            print(" | ".join(task_to_row(task)))
    finally:
        repository.close()


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TaskUtilityTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def run_gui(database_path: Path) -> None:
    repository = TaskRepository(database_path)
    root = tk.Tk()
    app = TaskUtilityApp(root, repository)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description="SQLite-backed fictional desktop task utility")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE, help="SQLite database path")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
    elif args.show:
        run_gui(args.database)
    else:
        run_demo(args.database)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Opening the GUI by default | Headless verification fails | Use default demo and explicit `--show` |
| Saving invalid records then fixing display | Bad data reaches storage | Validate before insert |
| Concatenating title into SQL | Injection and quoting risk | Bind values with placeholders |
| Sharing widget state with repository methods | Storage becomes hard to test | Pass plain dataclasses |
| Hiding database files from the learner | Debugging becomes confusing | Use explicit paths in examples |

## 💡 Reminder

A desktop database feature is not finished when the row appears on screen. It is finished when storage, search, refresh, and tests agree.

## 🧼 Clean-Code Lens

- Keep `TaskInput` separate from stored `Task` rows.
- Use `TaskRepository` as the only class that writes SQL.
- Keep `task_to_row()` and `summarize_tasks()` pure.
- Handle user-facing validation errors without raw tracebacks.
- Close database connections when the app or test ends.

## 🧪 Practice Tasks

1. Add a `notes` field to the GUI and save it through `TaskInput`.
2. Add a `delete_selected_task()` command with a confirmation dialog.
3. Add a repository method that counts open tasks without loading every row.
4. Add a file-based test that closes and reopens the database.
5. Write a privacy note for what the task utility should not store.

## ✅ Knowledge Check

1. Why does the capstone keep GUI launch behind `--show`?
2. Why does `TaskRepository` receive a database path instead of using a hidden global path?
3. What protects user-provided task titles from becoming SQL?
4. Why does the app refresh the table after a successful write?
5. What should happen to the database connection when the app closes?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Text widget, TaskInput notes, validate length, INSERT parameter
END

TASK 2
BEGIN
  CONSIDER: selected_task_id, messagebox.askyesno, repository delete, refresh
END

TASK 3
BEGIN
  CONSIDER: SELECT COUNT(*), WHERE status = 'open', integer result
END

TASK 4
BEGIN
  CONSIDER: explicit Path, close, reopen repository, list saved row
END

TASK 5
BEGIN
  CONSIDER: secrets, passwords, private customer details, raw full paths
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: headless default, testable path, placeholders, view follows storage, close resources
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)

## 🧭 Takeaways

- SQLite is a strong fit for small searchable desktop utilities.
- Repository methods keep storage behavior testable.
- Parameterized SQL is mandatory for user-provided values.
- GUI tables should refresh from repository results.
- `--test` and `--show` keep examples useful in both automated and interactive environments.

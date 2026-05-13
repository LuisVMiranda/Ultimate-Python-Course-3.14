# Polished Local Application Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small local desktop application with model, storage, presentation, and GUI layers.
- Store fictional service cases in SQLite with parameterized queries.
- Run deterministic tests without opening a GUI window.
- Launch the Tkinter interface only when explicitly requested.
- Prepare a portfolio handoff that explains strengths, limits, privacy, and review steps.

## 🧠 Layman Explanation

This capstone is the final desktop proof. You will build a local service-case tracker that can save fictional cases, list them, summarize status counts, and optionally open a Tkinter interface.

The app is intentionally modest. Its polish comes from clear boundaries, tests, safe storage, and honest handoff. Those habits matter more than adding ten half-finished features.

> Key mental model: a polished local app is a small promise kept completely.

## 🌍 Why This Matters

This project can become portfolio evidence because it combines the major Desktop and GUI realm skills:

| Skill | Where It Appears |
|---|---|
| Event-driven UI | Optional Tkinter shell |
| Forms and validation | `build_case()` |
| Local state | SQLite database |
| Tables and summaries | Treeview rows and status counts |
| Error feedback | Friendly status messages |
| Accessibility basics | Labels, keyboard shortcut, status text |
| Testing | Model and repository tests |
| Packaging readiness | Explicit `main()` and launch flags |

## 📚 Concept Walkthrough

The code below is one file so it is easy to run in a lesson, but it still keeps responsibilities in separate sections.

| Section | Responsibility |
|---|---|
| Constants and model | Allowed values and `ServiceCase` |
| Validation | Clean and validate form-like input |
| Repository | Own SQLite setup and queries |
| Presenters | Format rows and summaries |
| GUI | Own widgets and callbacks |
| Tests | Prove core behavior without GUI |
| CLI | Choose demo, tests, or GUI launch |

## 💻 Code Example: Complete Capstone

Save this as `desktop_portfolio_capstone.py`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sqlite3
import tempfile
import unittest


ALLOWED_PRIORITIES = ("Low", "Medium", "High")
ALLOWED_STATUSES = ("Open", "Waiting", "Resolved")
DEMO_DIR = Path(".generated-desktop-portfolio")


@dataclass(frozen=True)
class ServiceCase:
    title: str
    priority: str
    status: str
    note: str = ""
    case_id: int | None = None


def clean_text(value: str) -> str:
    return " ".join(value.strip().split())


def build_case(title: str, priority: str, status: str, note: str = "") -> ServiceCase:
    cleaned_title = clean_text(title)
    cleaned_priority = clean_text(priority).title()
    cleaned_status = clean_text(status).title()
    cleaned_note = note.strip()

    if not cleaned_title:
        raise ValueError("Title is required.")
    if len(cleaned_title) < 3:
        raise ValueError("Title must contain at least three characters.")
    if cleaned_priority not in ALLOWED_PRIORITIES:
        raise ValueError("Priority must be Low, Medium, or High.")
    if cleaned_status not in ALLOWED_STATUSES:
        raise ValueError("Status must be Open, Waiting, or Resolved.")
    if len(cleaned_note) > 240:
        raise ValueError("Note must stay under 240 characters.")

    return ServiceCase(
        title=cleaned_title,
        priority=cleaned_priority,
        status=cleaned_status,
        note=cleaned_note,
    )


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
                SELECT id, title, priority, status, note
                FROM service_cases
                ORDER BY
                    CASE priority
                        WHEN 'High' THEN 1
                        WHEN 'Medium' THEN 2
                        ELSE 3
                    END,
                    id
                """
            ).fetchall()
        finally:
            connection.close()
        return [
            ServiceCase(
                case_id=int(row["id"]),
                title=row["title"],
                priority=row["priority"],
                status=row["status"],
                note=row["note"],
            )
            for row in rows
        ]

    def count_by_status(self) -> dict[str, int]:
        counts = {status: 0 for status in ALLOWED_STATUSES}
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
        for row in rows:
            counts[row["status"]] = int(row["total"])
        return counts


def case_row(case: ServiceCase) -> tuple[str, str, str, str]:
    identifier = "-" if case.case_id is None else str(case.case_id)
    return (identifier, case.priority, case.status, case.title)


def summary_text(counts: dict[str, int]) -> str:
    total = sum(counts.values())
    parts = [f"{status}: {counts.get(status, 0)}" for status in ALLOWED_STATUSES]
    return f"Total: {total} | " + " | ".join(parts)


def seed_demo_cases(repository: CaseRepository) -> None:
    if repository.list_cases():
        return
    for case in (
        build_case("Printer offline in reception", "High", "Open", "Fictional demo case"),
        build_case("Replace lab keyboard", "Low", "Resolved", "Fictional demo case"),
        build_case("Waiting for monitor cable", "Medium", "Waiting", "Fictional demo case"),
    ):
        repository.add_case(case)


def show_gui(repository: CaseRepository) -> int:
    import tkinter as tk
    from tkinter import ttk

    repository.initialize()
    seed_demo_cases(repository)

    root = tk.Tk()
    root.title("Service Case Portfolio App")
    root.geometry("720x420")

    title_var = tk.StringVar()
    priority_var = tk.StringVar(value="Medium")
    status_var = tk.StringVar(value="Open")
    note_var = tk.StringVar()
    message_var = tk.StringVar(value="Ready.")

    frame = ttk.Frame(root, padding=12)
    frame.grid(row=0, column=0, sticky="nsew")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(0, weight=1)

    for index, label in enumerate(("Title", "Priority", "Status", "Note")):
        ttk.Label(frame, text=label).grid(row=index, column=0, sticky="w", pady=3)

    title_entry = ttk.Entry(frame, textvariable=title_var, width=42)
    title_entry.grid(row=0, column=1, sticky="ew", pady=3)
    ttk.Combobox(
        frame,
        textvariable=priority_var,
        values=ALLOWED_PRIORITIES,
        state="readonly",
    ).grid(row=1, column=1, sticky="ew", pady=3)
    ttk.Combobox(
        frame,
        textvariable=status_var,
        values=ALLOWED_STATUSES,
        state="readonly",
    ).grid(row=2, column=1, sticky="ew", pady=3)
    ttk.Entry(frame, textvariable=note_var).grid(row=3, column=1, sticky="ew", pady=3)

    columns = ("id", "priority", "status", "title")
    table = ttk.Treeview(frame, columns=columns, show="headings", height=8)
    for column in columns:
        table.heading(column, text=column.title())
    table.grid(row=5, column=0, columnspan=2, sticky="nsew", pady=10)
    frame.columnconfigure(1, weight=1)
    frame.rowconfigure(5, weight=1)

    def refresh_table() -> None:
        table.delete(*table.get_children())
        for case in repository.list_cases():
            table.insert("", tk.END, values=case_row(case))
        message_var.set(summary_text(repository.count_by_status()))

    def save_case() -> None:
        try:
            case = build_case(
                title_var.get(),
                priority_var.get(),
                status_var.get(),
                note_var.get(),
            )
            repository.add_case(case)
        except (ValueError, sqlite3.Error) as error:
            message_var.set(str(error))
            return
        title_var.set("")
        note_var.set("")
        refresh_table()

    ttk.Button(frame, text="Save Case", command=save_case).grid(row=4, column=1, sticky="e")
    ttk.Label(frame, textvariable=message_var).grid(row=6, column=0, columnspan=2, sticky="w")
    root.bind("<Control-Return>", lambda _event: save_case())
    root.bind("<F5>", lambda _event: refresh_table())

    refresh_table()
    title_entry.focus_set()
    root.mainloop()
    return 0


def run_demo(database_path: Path) -> int:
    repository = CaseRepository(database_path)
    repository.initialize()
    seed_demo_cases(repository)
    print(f"Database: {database_path}")
    for case in repository.list_cases():
        print(" | ".join(case_row(case)))
    print(summary_text(repository.count_by_status()))
    print("Use --show to open the GUI intentionally.")
    return 0


class DesktopPortfolioTests(unittest.TestCase):
    def make_repository(self) -> tuple[tempfile.TemporaryDirectory[str], CaseRepository]:
        temporary = tempfile.TemporaryDirectory()
        repository = CaseRepository(Path(temporary.name) / "cases.db")
        repository.initialize()
        return temporary, repository

    def test_build_case_normalizes_valid_input(self) -> None:
        case = build_case("  printer   offline  ", "high", "open")
        self.assertEqual(case.title, "printer offline")
        self.assertEqual(case.priority, "High")
        self.assertEqual(case.status, "Open")

    def test_build_case_rejects_invalid_priority(self) -> None:
        with self.assertRaisesRegex(ValueError, "Priority"):
            build_case("Printer offline", "urgent", "open")

    def test_repository_saves_and_lists_cases(self) -> None:
        temporary, repository = self.make_repository()
        with temporary:
            repository.add_case(build_case("Printer offline", "High", "Open"))
            cases = repository.list_cases()
            self.assertEqual(len(cases), 1)
            self.assertEqual(cases[0].title, "Printer offline")

    def test_summary_counts_all_statuses(self) -> None:
        temporary, repository = self.make_repository()
        with temporary:
            repository.add_case(build_case("Printer offline", "High", "Open"))
            repository.add_case(build_case("Cable pending", "Medium", "Waiting"))
            self.assertEqual(summary_text(repository.count_by_status()), "Total: 2 | Open: 1 | Waiting: 1 | Resolved: 0")

    def test_case_rows_hide_missing_identifier(self) -> None:
        row = case_row(build_case("Keyboard swap", "Low", "Resolved"))
        self.assertEqual(row, ("-", "Low", "Resolved", "Keyboard swap"))

    def test_seed_demo_cases_is_idempotent(self) -> None:
        temporary, repository = self.make_repository()
        with temporary:
            seed_demo_cases(repository)
            seed_demo_cases(repository)
            self.assertEqual(len(repository.list_cases()), 3)


def run_tests() -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DesktopPortfolioTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Desktop portfolio service-case tracker")
    parser.add_argument("--database", type=Path, default=DEMO_DIR / "service_cases.db")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.test:
        return run_tests()

    repository = CaseRepository(args.database)
    if args.show:
        return show_gui(repository)
    return run_demo(args.database)


if __name__ == "__main__":
    raise SystemExit(main())
```

Run the safe demo:

```powershell
uv run --python 3.14 python desktop_portfolio_capstone.py
```

Run the deterministic tests:

```powershell
uv run --python 3.14 python desktop_portfolio_capstone.py --test
```

Open the GUI intentionally:

```powershell
uv run --python 3.14 python desktop_portfolio_capstone.py --show
```

For portfolio review, record the test command, the storage path, the manual keyboard checks, and the known limits. This app uses fictional cases and local SQLite storage only.

## ⚠️ Common Mistakes

- Calling the project complete without running `--test`.
- Opening the GUI automatically in verification scripts.
- Saving real service records in a public portfolio demo.
- Forgetting that local database files can still contain private information.
- Adding background work before the current workflow actually needs it.
- Hiding known limits instead of presenting them as next steps.

## 💡 Reminder

The strongest beginner capstone is not the biggest app. It is the app whose promises are clear, tested, and honestly documented.

## 🧼 Clean-Code Lens

- Keep `build_case()` independent from Tkinter and SQLite.
- Keep SQL inside `CaseRepository`.
- Keep presentation helpers small and pure.
- Keep GUI launch behind `--show`.
- Keep tests deterministic and local.
- Keep portfolio data fictional.

## 🧪 Practice Tasks

1. Add a category field such as `Hardware`, `Software`, or `Access`.
2. Add a filter that shows only open cases.
3. Add a manual review checklist to a README.
4. Add a packaging note that explains what a future wheel or executable would need.
5. Add one test for an invalid status and one test for filtered listing.

## ✅ Knowledge Check

1. Which function validates user input before storage?
2. Which class owns SQL statements?
3. Why does the default command avoid opening the GUI?
4. What privacy risk still exists in a local SQLite file?
5. What should a reviewer run before manually launching the app?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: category constant, field, validation, table column
  UPDATE: tests and display row
END

TASK 2
BEGIN
  REPOSITORY: query by status
  UI: refresh table from filtered list
  TEST: open-only result
END

TASK 3
BEGIN
  INCLUDE: test command, demo command, --show, keyboard, storage path
END

TASK 4
BEGIN
  NOTE: pyproject, entry point, fresh environment, platform package
END

TASK 5
BEGIN
  ASSERT: ValueError for bad status
  ASSERT: filtered listing excludes resolved cases
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: build_case, CaseRepository, headless verification, local private data, --test
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Official Python 3.14 documentation: sqlite3](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Python Packaging User Guide: Packaging projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [TkDocs: Tkinter tutorial](https://tkdocs.com/tutorial/)

## 🧭 Takeaways

- A polished capstone keeps small promises completely.
- Local desktop apps still need privacy, testing, and handoff discipline.
- Tkinter code should coordinate validated, testable core behavior.
- `--test`, safe demo mode, and explicit `--show` make the project automation-friendly.
- This completes the Desktop and GUI realm's planned twelve-month draft.

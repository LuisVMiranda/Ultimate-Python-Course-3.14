# 02 - Project Architecture and Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small package layout with clear module responsibilities.
- Separate command-line parsing from business logic.
- Keep file input/output at the edges of the program.
- Create boundaries that make tests simpler and refactoring safer.

## 🧠 Layman Explanation

Architecture sounds fancy, but at this scale it means "where each kind of work belongs." In a kitchen, ingredients, cooking, serving, and cleaning are different activities. A small Python package benefits from the same separation. If every task happens in one large function, changing one thing can break everything else.

For `taskaudit`, the command line should collect paths and options. Parsing should read task rows. Validation should decide whether rows are acceptable. Analysis should calculate risk. Reporting should format results. These parts can talk to each other, but they should not all be tangled together.

> Mental model: put messy outside-world work at the edges and keep the center easy to test.

## 🌍 Why This Matters

Professional Python projects are rarely judged only by whether they work once. They are reviewed, changed, tested, and reused. Clear boundaries help teammates answer practical questions:

- Where do command-line options live?
- Where is a row validated?
- Which function decides whether a task is risky?
- Can the report format change without changing CSV parsing?
- Can tests call the logic without creating files every time?

These questions matter in junior roles because maintainability is part of the job.

## 📚 Suggested Package Layout

| Path | Responsibility | Should Avoid |
|---|---|---|
| `src/taskaudit/cli.py` | Parse arguments and call application services | Deep validation rules |
| `src/taskaudit/models.py` | Store structured task and report data | File reading |
| `src/taskaudit/parsing.py` | Convert CSV text rows into validated records | Markdown formatting |
| `src/taskaudit/analyzer.py` | Apply risk rules and totals | Command-line printing |
| `src/taskaudit/reporting.py` | Build Markdown report text | Reading input files |
| `tests/` | Prove behavior and edge cases | Depending on private local files |

## 💻 Boundary Example

The following example shows a clean center function. It accepts structured data and returns structured data. It does not know where the data came from.

```python
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Task:
    task_id: str
    title: str
    due_date: date
    priority: str
    status: str


def is_risky(task: Task, today: date) -> bool:
    is_overdue = task.due_date < today and task.status != "done"
    is_blocked = task.status == "blocked"
    is_high_priority = task.priority == "high" and task.status != "done"
    return is_overdue or is_blocked or is_high_priority
```

This function has no file paths, no command-line parser, and no printing. That makes it easy to test with a few task objects.

## 💻 Edge Example

The CLI boundary can stay thin. It should parse arguments, call the application function, and translate expected errors into useful messages.

```python
from argparse import ArgumentParser
from pathlib import Path


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="taskaudit",
        description="Audit task CSV files and write a Markdown risk report.",
    )
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_md", type=Path)
    return parser


def validate_distinct_paths(input_csv: Path, output_md: Path) -> None:
    if input_csv.resolve() == output_md.resolve():
        raise ValueError("Input and output paths must be different.")
```

The parser does not analyze tasks. The path validator does not write reports. Small boundaries prevent one file from becoming a hidden application.

## 🔐 Boundary Safety

Files, command-line arguments, and reports are trust boundaries. Treat them carefully.

| Boundary | Risk | Safer Habit |
|---|---|---|
| CLI paths | User can pass missing or same input/output paths | Validate before processing |
| CSV rows | Data may be malformed or private | Validate fields and avoid full-row leaks |
| Report output | Report may overwrite important files | Use explicit output path and parent checks |
| Logs/errors | Messages may expose sensitive titles | Mention row number and problem category |
| Tests | Tests may depend on local machine state | Use temporary directories and fake data |

## ⚠️ Common Mistakes

- Putting all project code inside `cli.py`.
- Letting report formatting call `argparse`.
- Validating data only after analysis has already started.
- Returning strings when a structured object would be clearer.
- Reading real files in every unit test.
- Creating module names like `helpers.py` that hide responsibilities.

## 💡 Reminder

Architecture is useful when it makes change safer. If a module name does not explain a responsibility, the boundary is probably unclear.

## 🧼 Clean-Code Lens

- Keep the CLI as an adapter, not the whole program.
- Put business rules in functions that accept and return normal Python objects.
- Use dataclasses for stable records when dictionaries become unclear.
- Keep file reading and file writing close to the outside edge.
- Prefer explicit module names over vague utility buckets.
- Make invalid states hard to pass deeper into the program.

## 🧪 Practice Tasks

1. Draw the `taskaudit` flow from CLI arguments to Markdown report.
2. Create a module responsibility table for your capstone package.
3. Write a small `Task` dataclass for validated task records.
4. Write an `is_risky()` function that does not read files or print output.
5. List three tests that become easier because of this boundary.

## ✅ Knowledge Check

1. Why should CLI parsing be separate from business logic?
2. What makes file input/output an edge of the program?
3. Why can a dataclass be clearer than a dictionary for validated records?
4. What is the risk of a vague `helpers.py` module?
5. How do boundaries support refactoring?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: argparse, path validation, parsing, analysis, reporting, write file
END

TASK 2
BEGIN
  CONSIDER: cli, models, parsing, analyzer, reporting, tests
END

TASK 3
BEGIN
  CONSIDER: id, title, due_date, priority, status, frozen dataclass
END

TASK 4
BEGIN
  CONSIDER: overdue, blocked, high priority, done status, today parameter
END

TASK 5
BEGIN
  CONSIDER: pure function tests, parser tests, report formatting tests
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: separation, trust boundary, structure, vague ownership, safer change
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Small packages still need architecture.
- Clean boundaries keep the center of the program testable.
- CLI, files, and reports should stay at the edges.
- Module names should describe responsibilities.
- Good architecture makes refactoring less risky.


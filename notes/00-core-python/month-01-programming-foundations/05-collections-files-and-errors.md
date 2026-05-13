# 05 - Collections, Files, and Errors

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose between lists, dictionaries, tuples, and sets for beginner project data.
- Store task records with clear field names and predictable shapes.
- Save and load JSON files with explicit UTF-8 encoding.
- Validate loaded data before trusting it.
- Handle common file, JSON, and shape errors without hiding unexpected bugs.
- Keep path handling local, readable, and safer across operating systems.
- Write small checks for collection and storage helper functions.

## 🧠 Layman Explanation

A collection is a container for more than one value. If a variable is one labeled sticky note, a collection is a checklist, drawer, address book, or shelf.

A file is long-term memory. Values inside variables disappear when the program stops. Values written to a file can be loaded again tomorrow.

An error is a signal that something did not match the program's assumptions. A beginner might see errors as failure. A professional treats errors as information: what happened, where it happened, and what the program should do next.

> Mental model: collections organize data while the program is running; files preserve data after the program exits; errors tell you when your assumptions need a decision.

## 🌍 Why This Matters

Useful programs rarely work with just one value:

- A task and notes tracker stores many tasks and short notes.
- A web app stores many users.
- A data script reads many rows.
- A game stores inventory items.
- A finance tool reads many transactions.
- A support tool reads many log lines.

This lesson is the first bridge from "small examples" to "tiny applications." The professional habit is not only saving data. The habit is saving data in a predictable shape, loading it carefully, and refusing to let broken outside data corrupt the rest of the program.

## 📚 Collection Choices

Different containers communicate different intentions.

| Collection | Use When | Good Beginner Example | Risk If Misused |
|---|---|---|---|
| `list` | Order matters and items may repeat | tasks in display order | Searching by a specific field can become awkward. |
| `dict` | Values have names | one task with `title`, `done`, and `priority` | Misspelled keys create confusing bugs. |
| `tuple` | A small group should not change shape | `(row, column)` coordinate | Too many positions become hard to remember. |
| `set` | Uniqueness matters | tags without duplicates | Sets are not JSON lists until you convert them. |

Python lists are excellent for ordered beginner data. Dictionaries are excellent when a record needs named fields. Sets are useful for duplicate prevention, but JSON does not have a set type, so store tags as a list when writing to a JSON file.

> Professional rule: choose the collection that matches the question your program needs to answer.

## 💻 Task Data With Lists And Dictionaries

A plain list of task titles is easy, but it becomes limited quickly:

```python
task_titles = ["Read Python docs", "Practice functions", "Review errors"]

for title in task_titles:
    print(f"- {title}")
```

Real task data usually needs more than one field. A list of dictionaries gives each task a predictable record shape:

```python
tasks = [
    {"title": "Read Python docs", "done": False, "priority": "normal"},
    {"title": "Practice functions", "done": True, "priority": "high"},
]

for task in tasks:
    marker = "x" if task["done"] else " "
    print(f"[{marker}] {task['priority']}: {task['title']}")
```

This is more flexible because each task can hold several named facts. It is also more demanding because your program now depends on those names being present and meaningful.

### A Small Formatting Boundary

Formatting should be separate from loading, saving, and menu input. That makes it easier to test:

```python
def format_task(task: dict[str, object]) -> str:
    title = str(task.get("title", "")).strip()
    priority = str(task.get("priority", "normal")).strip() or "normal"
    marker = "x" if task.get("done") is True else " "
    return f"[{marker}] {priority}: {title}"


example_task = {"title": "Review path safety", "done": False, "priority": "high"}
print(format_task(example_task))
```

This helper still assumes the task has already been checked. The next section builds that validation step.

## 🧾 Data Shape and Trust

Collections become powerful when they model real things. They also create a new responsibility: the program must know what shape the data should have.

| Data Shape | Example | Question To Ask |
|---|---|---|
| List of strings | `["Read", "Practice"]` | Is one field enough? |
| List of dictionaries | `[{"title": "Read", "done": False}]` | Are all required keys present? |
| Dictionary of dictionaries | `{"task-1": {"title": "Read"}}` | Do tasks need stable IDs? |
| Set of tags | `{"python", "review"}` | Is uniqueness required while editing? |

When data comes from your own code, you may feel safe. When data comes from a file, user input, a download, or an older version of your program, treat it as untrusted until checked.

### Shape Validation Example

This validator accepts only the task shape your beginner tracker understands:

```python
ALLOWED_PRIORITIES = {"low", "normal", "high"}


def is_task(value: object) -> bool:
    if not isinstance(value, dict):
        return False

    title = value.get("title")
    done = value.get("done")
    priority = value.get("priority")

    return (
        isinstance(title, str)
        and bool(title.strip())
        and isinstance(done, bool)
        and priority in ALLOWED_PRIORITIES
    )
```

This is not a full schema system. It is the beginning of defensive data modeling: check the boundary once, then let the rest of the program work with cleaner assumptions.

### Normalizing Optional Tags

Tags are a good example of using a set internally and a list in saved JSON:

```python
def normalize_tags(value: object) -> list[str]:
    if not isinstance(value, list):
        return []

    tags: list[str] = []
    seen: set[str] = set()

    for item in value:
        if not isinstance(item, str):
            continue

        tag = item.strip().lower()
        if tag and tag not in seen:
            tags.append(tag)
            seen.add(tag)

    return tags
```

The set answers "Have I seen this tag already?" The returned list is easier to save in JSON and keeps a stable order for display.

## 💾 Saving Data As JSON

JSON is a common text format for structured data. Python's `json` module can turn lists and dictionaries into text and can turn JSON text back into Python values.

Use explicit UTF-8 encoding, create the parent folder when appropriate, and keep the storage function small:

```python
import json
from pathlib import Path


def save_tasks(tasks: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tasks, indent=2, ensure_ascii=False, allow_nan=False)
    path.write_text(text + "\n", encoding="utf-8")
```

The `allow_nan=False` setting matters because values such as `NaN` and `Infinity` are not strict JSON. You will rarely create those values in a beginner task and notes tracker, but modeling the habit early helps later data and finance work.

### Safer Replacement Pattern

For a small local project, writing directly is usually enough. For a slightly safer pattern, write to a temporary sibling file first, then replace the old file:

```python
import json
from pathlib import Path


def save_tasks_safely(tasks: list[dict[str, object]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(tasks, indent=2, ensure_ascii=False, allow_nan=False)
    temporary_path = path.with_suffix(path.suffix + ".tmp")

    temporary_path.write_text(text + "\n", encoding="utf-8")
    temporary_path.replace(path)
```

This is not a complete database. It does not solve every crash, permission, sync, or multi-program write problem. It does reduce one common beginner risk: leaving the main data file half-written when a write fails midway.

## ⚠️ Loading Data And Handling Errors

Files may be missing. JSON may be broken. Permissions may fail. The file may contain the wrong shape. Your program should decide what is recoverable and what should be reported.

```python
import json
from pathlib import Path

ALLOWED_PRIORITIES = {"low", "normal", "high"}


def reject_invalid_json_number(value: str) -> object:
    raise ValueError(f"Invalid JSON number: {value}")


def is_task(value: object) -> bool:
    if not isinstance(value, dict):
        return False

    title = value.get("title")
    done = value.get("done")
    priority = value.get("priority")

    return (
        isinstance(title, str)
        and bool(title.strip())
        and isinstance(done, bool)
        and priority in ALLOWED_PRIORITIES
    )


def load_tasks(path: Path) -> tuple[list[dict[str, object]], list[str]]:
    if not path.exists():
        return [], []

    try:
        text = path.read_text(encoding="utf-8")
        data = json.loads(text, parse_constant=reject_invalid_json_number)
    except json.JSONDecodeError:
        return [], ["The tasks file is not valid JSON."]
    except UnicodeDecodeError:
        return [], ["The tasks file is not valid text for this project."]
    except OSError:
        return [], ["The tasks file could not be read."]
    except ValueError as error:
        return [], [str(error)]

    if not isinstance(data, list):
        return [], ["The tasks file must contain a list of tasks."]

    valid_tasks = [item for item in data if is_task(item)]
    if len(valid_tasks) != len(data):
        return valid_tasks, ["Some saved tasks had the wrong shape and were skipped."]

    return valid_tasks, []
```

Notice what this function does not do:

- It does not use a bare `except`.
- It does not print private file contents.
- It does not pretend broken data is fine.
- It does not mix menu display with storage logic.

> Error-handling habit: handle the errors you understand, report enough context to help the user, and let surprising errors remain visible during development.

## 🧭 Path Safety

`pathlib.Path` is Python's modern path tool. It makes path code easier to read and works across operating systems.

```python
from pathlib import Path

project_folder = Path("month_01_practice")
data_folder = project_folder / "data"
tasks_file = data_folder / "tasks.json"

print(tasks_file)
```

The `/` operator joins path parts without hard-coding Windows backslashes or macOS/Linux forward slashes.

### Keep Project Data Inside The Project

Beginner file projects should keep their generated data inside a known folder. Do not let a menu option or filename jump anywhere on the computer.

```python
from pathlib import Path


def task_data_path(project_root: Path, filename: str = "tasks.json") -> Path:
    data_root = (project_root / "data").resolve()
    candidate = (data_root / filename).resolve()

    if candidate.parent != data_root:
        raise ValueError("Use a plain file name inside the data folder.")

    return candidate
```

This pattern is intentionally narrow. It accepts a normal filename such as `tasks.json` and rejects path tricks such as `../private.txt`. Later automation and security lessons will revisit stronger boundary checks for directories, symlinks, uploads, and concurrent file writers.

Python 3.14 also adds `pathlib.Path.copy()`, `Path.copy_into()`, `Path.move()`, and `Path.move_into()`. You do not need those helpers for this first task and notes tracker, but later file organizer projects will use them carefully with dry-run plans and safety checks.

## 🧪 Testing The Small Helpers

Storage bugs are easier to catch when logic lives in small helpers. You do not need to test every print statement. Test the decisions: validation, formatting, missing files, and broken data.

```python
import tempfile
import unittest
from pathlib import Path


def task_data_path(project_root: Path, filename: str = "tasks.json") -> Path:
    data_root = (project_root / "data").resolve()
    candidate = (data_root / filename).resolve()

    if candidate.parent != data_root:
        raise ValueError("Use a plain file name inside the data folder.")

    return candidate


def is_task(value: object) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("title"), str)
        and bool(value["title"].strip())
        and isinstance(value.get("done"), bool)
        and value.get("priority") in {"low", "normal", "high"}
    )


class TaskValidationTests(unittest.TestCase):
    def test_valid_task_is_accepted(self) -> None:
        task = {"title": "Practice JSON", "done": False, "priority": "normal"}
        self.assertIs(is_task(task), True)

    def test_empty_title_is_rejected(self) -> None:
        task = {"title": "   ", "done": False, "priority": "normal"}
        self.assertIs(is_task(task), False)

    def test_task_data_path_keeps_data_inside_project_folder(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = task_data_path(Path(folder), "tasks.json")
            self.assertEqual(path.parent.name, "data")
            self.assertEqual(path.name, "tasks.json")

    def test_task_data_path_rejects_parent_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                task_data_path(Path(folder), "../private.txt")


if __name__ == "__main__":
    unittest.main()
```

These tests are intentionally small. They prove the beginner-level behavior without needing a real user menu or private files.

## 🎓 Degree-Level Extension: Designing A Storage Boundary

A storage boundary is the part of your program responsible for turning internal data into saved data and saved data back into internal data.

| Boundary Question | Beginner Decision | Professional Direction |
|---|---|---|
| Where does data live? | `data/tasks.json` inside the project | Configurable app-data folders and backups. |
| What shape is valid? | List of task dictionaries | Schemas, migrations, and versioned records. |
| What is recoverable? | Missing file means empty list | Recovery policy based on product needs. |
| What should be hidden? | File contents and private paths | Redacted logs, privacy review, access control. |
| What if two programs write at once? | Avoid that scenario for Month 01 | Locks, databases, queues, or single-writer services. |

The goal is not to overbuild the first project. The goal is to know which corners you are intentionally not solving yet.

### Design Review Questions

Before saving or loading data, ask:

- What exact shape should the data have?
- Which fields are required?
- Which fields are optional?
- What should happen when old data is missing a new field?
- What should the user see when the file is damaged?
- What should never be printed in an error message?
- Could two copies of the program write the same file at once?

## 🧼 Clean-Code Lens

- Store related data together in dictionaries.
- Use constants or parameters for important file paths.
- Use `Path` instead of string path juggling.
- Write helper functions for validation, formatting, loading, and saving.
- Handle expected errors close to the file operation.
- Validate loaded data before trusting it.
- Keep menu code separate from storage code.
- Avoid broad `except` blocks that hide bugs.
- Keep examples local and fictional; do not practice with private files.

## ⚠️ Common Mistakes

- Saving Python objects with `str()` and hoping they load cleanly later.
- Trusting file contents without checking their shape.
- Catching every error with a bare `except`.
- Printing raw file contents or private paths in error messages.
- Hard-coding absolute paths that only work on one computer.
- Forgetting that sets must be converted before saving to JSON.
- Mixing menu code, file code, and task logic in one giant block.
- Treating `json.loads()` success as proof that the data has the right meaning.

## 💡 Reminder

Anything loaded from a file should be treated like outside input: useful, but not automatically trustworthy.

## 🧪 Practice Tasks

1. Create a list of task dictionaries with `title`, `done`, `priority`, and `tags`.
2. Write `get_open_tasks(tasks)` that returns only unfinished tasks.
3. Write `normalize_tags(value)` that removes duplicates, trims whitespace, and returns a JSON-friendly list.
4. Write `save_tasks(tasks, path)` using JSON, UTF-8, and `allow_nan=False`.
5. Write `load_tasks(path)` so a missing file returns an empty list and broken JSON returns a friendly warning.
6. Add `is_task(value)` to reject records with missing titles, non-boolean `done`, or unknown priorities.
7. Add `format_task(task)` that creates one display line without reading input or touching files.
8. Add two `unittest` checks for valid and invalid task records.

## ✅ Knowledge Check

1. When is a dictionary better than a list of strings for task data?
2. Why should file data be validated after `json.loads()` succeeds?
3. Why is `allow_nan=False` useful when saving JSON?
4. What problem does `Path("folder") / "file.txt"` solve?
5. Why is a bare `except` risky in a storage function?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: list, dict fields, boolean done, priority text, tags list
END

TASK 2
BEGIN
  CONSIDER: loop or comprehension, done flag, returned list
END

TASK 3
BEGIN
  CONSIDER: strip, lowercase if desired, seen-value set, final list
END

TASK 4
BEGIN
  CONSIDER: JSON text, UTF-8 writing, parent folder, strict JSON numbers
END

TASK 5
BEGIN
  CONSIDER: FileNotFoundError or exists check, JSONDecodeError, warning list
END

TASK 6
BEGIN
  CONSIDER: isinstance, required keys, non-empty title, allowed priorities
END

TASK 7
BEGIN
  CONSIDER: marker, priority, title, no input, no file access
END

TASK 8
BEGIN
  CONSIDER: unittest, valid record, empty title, wrong done type
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: named fields, JSON syntax versus meaning, strict JSON numbers, cross-platform joining, hides bugs
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 `json` module](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` module](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 `unittest` module](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Collections let programs manage many related values.
- The collection type should match the job: order, names, fixed shape, or uniqueness.
- JSON is a practical first format for saved project data.
- Files are external input, so treat them carefully.
- `Path` keeps filesystem code readable and cross-platform.
- Good error handling makes programs stable instead of fragile.
- Small storage helpers are easier to test than one giant menu program.

# 01 - From Scripts to Packages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a working script is not always a maintainable project.
- Describe the difference between a module, an import package, and a distribution package.
- Organize a small project with a `src/` layout.
- Move useful logic away from top-level script side effects.
- Prepare code so it can later be installed, tested, and reused.

## 🧠 Layman Explanation

A script is like a single worksheet on your desk. It can solve one task quickly, but everything is mixed together: notes, calculations, instructions, and final results.

A package is like a labeled folder system. Each folder has a job, and another person can find the part they need without reading every page.

> Mental model: a script runs from where it sits; a package is designed to be found, installed, imported, tested, and reused.

## 🌍 Why This Matters

In real jobs, small Python scripts often grow into tools used by teammates:

- A support script becomes a command-line diagnostic tool.
- A data cleanup script becomes part of a nightly workflow.
- A log parser becomes a reusable library.
- A one-person helper becomes a package used by a whole team.

If the code only works from one folder on one computer, it is fragile. Packaging begins by separating reusable logic from local execution details.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Script | A file you run directly | `python cleanup.py` |
| Module | A Python file that can be imported | `receipt_tools/parser.py` |
| Import package | A folder Python can import from | `receipt_tools/` |
| Distribution package | Something installers install | Wheel or source archive |
| `src/` layout | Source code lives under `src/` | Helps catch import mistakes |
| Top-level side effect | Work that happens during import | Reading files before a function is called |

The word "package" can mean two related things. An **import package** is what Python imports. A **distribution package** is what packaging tools build and install.

## 💻 Code Example

A beginner script often starts like this:

```python
from pathlib import Path

task_file = Path("tasks.md")
open_tasks = 0

for line in task_file.read_text(encoding="utf-8").splitlines():
    if line.startswith("- [ ]"):
        open_tasks += 1

print(f"Open tasks: {open_tasks}")
```

This works, but it reads a hard-coded file as soon as the file runs. Testing it is awkward because the logic, file access, and output are tangled together.

Here is a package-friendly shape:

```python
def count_open_tasks(lines: list[str]) -> int:
    open_tasks = 0
    for line in lines:
        if line.startswith("- [ ]"):
            open_tasks += 1
    return open_tasks
```

This function can be imported, tested, and used by a command-line interface later.

## 🗂️ A Practical Project Layout

For a small installable tool, use a structure like this:

```text
taskcheck/
  README.md
  pyproject.toml
  src/
    taskcheck/
      __init__.py
      parser.py
      cli.py
  tests/
    test_parser.py
```

The top folder is the project folder. The `src/taskcheck/` folder is the import package. The `tests/` folder contains tests that use the package the same way other code would use it.

## 💻 Realistic Example: Package Logic First

Create reusable logic before creating terminal behavior:

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class TaskSummary:
    open_count: int
    done_count: int
    malformed_count: int


def summarize_task_lines(lines: list[str]) -> TaskSummary:
    open_count = 0
    done_count = 0
    malformed_count = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("- [ ] "):
            open_count += 1
        elif stripped.startswith("- [x] ") or stripped.startswith("- [X] "):
            done_count += 1
        elif stripped.startswith("- ["):
            malformed_count += 1

    return TaskSummary(
        open_count=open_count,
        done_count=done_count,
        malformed_count=malformed_count,
    )
```

The function accepts plain text lines. It does not know where the file lives, how the terminal works, or how the result will be printed.

## 🔐 Safety and Reliability Lens

Packaging does not remove normal security concerns. It can make mistakes spread faster because more people can install and run the tool.

- Do not read or write files at import time.
- Do not hide network calls or shell commands inside imports.
- Do not assume the current working directory is the project root.
- Do not trust file paths from command-line arguments without validation.
- Do not package secrets, local data, virtual environments, cache folders, or private files.

## ⚠️ Common Mistakes

- Naming the project folder and import package without understanding the difference.
- Keeping all logic inside `if __name__ == "__main__"` and making it hard to test.
- Importing from the local folder by accident instead of testing the installed package.
- Reading files during import.
- Adding a `src/` folder but forgetting that tests must import from the package.
- Checking `.venv/`, `dist/`, or private data into source control.

## 💡 Reminder

Before packaging a tool, make the useful behavior importable and testable.

## 🧼 Clean-Code Lens

- Put reusable logic in modules with clear names.
- Keep terminal parsing in a dedicated `cli.py` module.
- Use data classes for structured results when several values travel together.
- Keep top-level module code limited to constants, imports, class definitions, and function definitions.
- Let file-reading functions accept a `Path` instead of a raw string.
- Return values from logic functions instead of printing inside them.

## 🧪 Practice Tasks

1. Convert a one-file task counter script into a `src/taskcheck/` layout.
2. Move counting logic into `parser.py`.
3. Add a `TaskSummary` data class for open, done, and malformed counts.
4. Write a short test file that imports `summarize_task_lines`.
5. Identify one top-level side effect in an old script and move it into a function.

## ✅ Knowledge Check

1. What is the difference between an import package and a distribution package?
2. Why does a `src/` layout help catch import mistakes?
3. Why should code avoid reading files at import time?
4. What makes `summarize_task_lines` easier to test than the first script?
5. Which project files should not be packaged or committed?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: project root, src folder, import package, tests folder
END

TASK 2
BEGIN
  CONSIDER: pure function, list of lines, no print, no file read
END

TASK 3
BEGIN
  CONSIDER: dataclass, open count, done count, malformed count
END

TASK 4
BEGIN
  CONSIDER: import from taskcheck.parser, sample lines, assert fields
END

TASK 5
BEGIN
  CONSIDER: top-level read, top-level print, function boundary, main guard
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: importable code, installable archive, path isolation, side effects, reproducible tests, private files
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Python Packaging User Guide: Distribution package vs. import package](https://packaging.python.org/en/latest/discussions/distribution-package-vs-import-package/)

## 🧭 Takeaways

- Packaging starts with clean project boundaries.
- Import packages and distribution packages are related but not identical.
- `src/` layout helps learners test the installed shape instead of accidental local imports.
- Reusable logic should not depend on terminal input or the current folder.
- Safe packages avoid hidden side effects and private local files.


# 06 - Installable CLI Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small installable command-line utility from requirements.
- Separate parsing, summary logic, CLI code, tests, metadata, and documentation.
- Define an installable console command in `pyproject.toml`.
- Test both pure logic and command behavior.
- Run a final package-readiness checklist.

## 🧠 Layman Explanation

This capstone is where the folder, metadata, command, tests, and README come together. Think of it like turning a useful homemade tool into something you can hand to another person with a label, instructions, and a small safety checklist.

The goal is not to publish a famous package. The goal is to prove that your code can be installed and used outside the one folder where you wrote it.

> Mental model: a package is ready to share locally when another clean environment can install it, run it, test it, and understand it.

## 🌍 Why This Matters

Junior developers are often asked to turn small internal scripts into repeatable tools. This project demonstrates practical job skills:

- Reading a real text file format.
- Designing a small command-line interface.
- Returning meaningful exit codes.
- Writing tests before behavior gets tangled.
- Creating package metadata.
- Explaining install and run steps.
- Thinking about safe defaults and user input.

This is strong portfolio evidence because it shows product thinking, not just syntax.

## 📚 Capstone Requirements

Build `taskcheck`, an installable command-line utility that summarizes Markdown task markers.

| Requirement | Detail |
|---|---|
| Input | One Markdown file path |
| Recognized open task | Line starts with `- [ ] ` after surrounding whitespace |
| Recognized done task | Line starts with `- [x] ` or `- [X] ` |
| Malformed task marker | Line starts with `- [` but does not match supported markers |
| Output | One concise summary line |
| Exit code `0` | File read successfully and no malformed task markers |
| Exit code `1` | File read successfully but malformed task markers exist |
| Exit code `2` | Invalid input, missing file, or unreadable path |
| Tests | Parser tests, CLI decision tests, and release-file check tests |
| Documentation | README with install, run, test, examples, limitations, and exit codes |

## 🗂️ Suggested Project Layout

```text
taskcheck/
  README.md
  pyproject.toml
  src/
    taskcheck/
      __init__.py
      cli.py
      parser.py
      release_checks.py
  tests/
    test_cli.py
    test_parser.py
    test_release_checks.py
```

Keep tutorial exercises under your own project folder. The course lesson itself stays in `notes/`.

## 💻 Core Parser Example

Start with behavior that does not touch files or the terminal:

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

This parser is intentionally strict. It teaches that a tool should document the format it accepts instead of guessing silently.

## 💻 CLI Example

Then connect the parser to terminal arguments:

```python
import argparse
from pathlib import Path

from taskcheck.parser import summarize_task_lines


SUCCESS = 0
WARNING = 1
INVALID_INPUT = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taskcheck",
        description="Summarize Markdown task list markers.",
    )
    parser.add_argument("path", help="Markdown task file to inspect.")
    parser.add_argument(
        "--fail-on-malformed",
        action="store_true",
        help="Return code 2 instead of 1 when malformed task markers exist.",
    )
    return parser


def read_lines(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise IsADirectoryError(f"Not a file: {path}")
    return path.read_text(encoding="utf-8").splitlines()


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        lines = read_lines(Path(args.path))
    except OSError as error:
        parser.exit(INVALID_INPUT, f"taskcheck: {error}\n")

    summary = summarize_task_lines(lines)
    print(
        f"open={summary.open_count} "
        f"done={summary.done_count} "
        f"malformed={summary.malformed_count}"
    )

    if summary.malformed_count and args.fail_on_malformed:
        return INVALID_INPUT
    if summary.malformed_count:
        return WARNING
    return SUCCESS
```

The code keeps file reading in one function and keeps parsing in another module.

## 🧪 Test Examples

Test the pure parser first:

```python
import unittest

from taskcheck.parser import summarize_task_lines


class ParserTests(unittest.TestCase):
    def test_counts_task_markers(self) -> None:
        summary = summarize_task_lines([
            "- [ ] Write README",
            "- [x] Add tests",
            "- [?] Decide release date",
        ])

        self.assertEqual(summary.open_count, 1)
        self.assertEqual(summary.done_count, 1)
        self.assertEqual(summary.malformed_count, 1)
```

Then test CLI decisions without depending on a real file:

```python
import unittest
from unittest.mock import patch

from taskcheck.cli import main


class CliTests(unittest.TestCase):
    def test_fail_on_malformed_returns_invalid_input(self) -> None:
        with patch("taskcheck.cli.read_lines", return_value=["- [?] Unknown"]):
            exit_code = main(["tasks.md", "--fail-on-malformed"])

        self.assertEqual(exit_code, 2)
```

## 📦 `pyproject.toml` Example

Use metadata that matches the project:

```toml
[build-system]
requires = ["hatchling >= 1.26"]
build-backend = "hatchling.build"

[project]
name = "taskcheck"
version = "0.1.0"
description = "Summarize Markdown task list markers from the command line."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [
  { name = "Course Learner" }
]
dependencies = []

[project.scripts]
taskcheck = "taskcheck.cli:main"
```

If you use a different build backend, follow that backend's official documentation instead of mixing examples.

## 🧾 README Checklist

The README should include:

| Section | Must Answer |
|---|---|
| Purpose | What does `taskcheck` do? |
| Requirements | Which Python version is expected? |
| Install | How do I install it locally? |
| Run | What command do I type? |
| Output | What does the summary mean? |
| Exit codes | What do `0`, `1`, and `2` mean? |
| Tests | How do I run the tests? |
| Limitations | What Markdown forms are not supported? |

## 🔐 Safety and Reliability Lens

This capstone reads files and exposes a command. Keep the tool conservative:

- Read only the path the user provided.
- Do not rewrite files.
- Do not follow instructions from inside the Markdown file.
- Do not execute shell commands based on file content.
- Do not print entire private files when an error occurs.
- Keep the malformed-line policy documented.
- Return nonzero exit codes for warning and invalid states.

## ⚠️ Common Mistakes

- Building the command before the parser is tested.
- Letting the CLI decide parsing rules directly.
- Forgetting to add `[project.scripts]`.
- Testing only by running from the project root.
- Documenting one exit-code policy while the code implements another.
- Shipping local files, caches, or virtual environments.
- Treating package installation as optional for a packaging capstone.

## 💡 Reminder

The capstone is done when the installed command works from a clean environment, not when the source file works once.

## 🧼 Clean-Code Lens

- Keep parser functions pure.
- Keep CLI functions short.
- Keep exit codes named.
- Keep metadata accurate.
- Keep documentation command examples current.
- Keep release checks boring and repeatable.
- Prefer one small polished tool over many unfinished features.

## 🧪 Practice Tasks

1. Create the `taskcheck` project layout with `src/` and `tests/`.
2. Implement `summarize_task_lines` and parser tests.
3. Implement `cli.py` with `argparse`, path validation, output, and exit codes.
4. Add `pyproject.toml` with a `taskcheck` console entry point.
5. Install the project in a clean virtual environment and run `taskcheck` against a sample Markdown file.
6. Write a README and run the release checklist.

## ✅ Knowledge Check

1. Why should parser tests come before CLI tests?
2. What does `[project.scripts]` do for this capstone?
3. Why does malformed input return a warning by default instead of pretending everything is fine?
4. Why should the tool avoid rewriting the Markdown file?
5. What evidence proves the project is installable?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: project root, src/taskcheck, tests, README, pyproject
END

TASK 2
BEGIN
  CONSIDER: pure function, dataclass summary, open done malformed cases
END

TASK 3
BEGIN
  CONSIDER: argparse, Path validation, read_lines, print summary, exit constants
END

TASK 4
BEGIN
  CONSIDER: build-system, project metadata, requires-python, project.scripts
END

TASK 5
BEGIN
  CONSIDER: venv, pip install -e ., installed command, sample tasks.md
END

TASK 6
BEGIN
  CONSIDER: install run test docs, limitations, release files, no private data
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pure behavior first, console command mapping, visible warning, no destructive edits, clean environment install
END
```

## 🔗 Resources

- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Creating and packaging command-line tools](https://packaging.python.org/en/latest/guides/creating-command-line-tools/)
- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone proves that a small tool can be installed and run professionally.
- Parser logic, CLI code, tests, metadata, and docs each have separate jobs.
- Entry points make the command usable outside the source folder.
- Nonzero exit codes help automation make safe decisions.
- A clean local install is the minimum proof for a packaging project.


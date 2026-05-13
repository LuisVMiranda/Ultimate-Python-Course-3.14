# 03 - Installable CLI Entry Points

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a command-line entry point is.
- Build a small `argparse` interface around reusable logic.
- Return meaningful process exit codes.
- Test CLI behavior without depending on a real terminal session.
- Avoid unsafe file path and output habits in command-line tools.

## 🧠 Layman Explanation

An entry point is a front door. Instead of telling users to remember a file path like `python src/taskcheck/cli.py`, an installed package can give them a normal command like `taskcheck`.

The command should be a thin front door. It should collect input, call tested logic, print the result, and exit clearly.

> Mental model: the CLI should be a small adapter around code that already works without the terminal.

## 🌍 Why This Matters

Command-line tools are common in developer jobs, QA automation, support engineering, DevOps, data workflows, and backend maintenance. A good CLI is predictable:

- It has help text.
- It validates arguments.
- It reports errors clearly.
- It returns exit codes that scripts can use.
- It does not depend on being run from a special folder.

Installable entry points make the tool feel professional because users run a command, not a source file.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Entry point | Installed command that calls a Python function | `taskcheck` |
| `argparse` | Standard library CLI parser | Reads options and paths |
| Standard output | Normal command result stream | Summary text |
| Standard error | Problem report stream | Invalid file message |
| Exit code | Number that says how the command ended | `0` success, nonzero issue |
| Thin CLI | Terminal code kept small | Logic remains testable |

Python 3.14 adds `argparse` improvements such as optional suggestions and color support. This course keeps examples simple and portable while noting those features when they help.

## 💻 Code Example

A clean CLI has a `main` function that accepts an optional argument list. This makes tests easier.

```python
import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taskcheck",
        description="Summarize Markdown task list markers.",
    )
    parser.add_argument("path", help="Path to a Markdown task file.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    print(f"Would inspect: {args.path}")
    return 0
```

The optional `argv` parameter lets tests call `main(["tasks.md"])` without changing global `sys.argv`.

## 🧩 Realistic Example: CLI Around Task Logic

The CLI should call reusable functions from the package:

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
    parser.add_argument("path", help="Markdown file to inspect.")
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

    path = Path(args.path)
    try:
        lines = read_lines(path)
    except OSError as error:
        parser.exit(INVALID_INPUT, f"taskcheck: {error}\n")

    summary = summarize_task_lines(lines)
    print(
        f"open={summary.open_count} "
        f"done={summary.done_count} "
        f"malformed={summary.malformed_count}"
    )

    if summary.malformed_count:
        return WARNING
    return SUCCESS
```

The path handling is explicit. The CLI prints a machine-friendly summary, and malformed task markers produce a warning exit code.

## 🧪 Testing CLI Behavior

Tests can start with parser and logic boundaries. Later, they can capture output.

```python
import unittest
from unittest.mock import patch

from taskcheck.cli import main


class CliTests(unittest.TestCase):
    def test_main_reports_summary(self) -> None:
        with patch(
            "taskcheck.cli.read_lines",
            return_value=["- [ ] Ship release notes", "- [x] Write tests"],
        ):
            exit_code = main(["tasks.md"])

        self.assertEqual(exit_code, 0)

    def test_main_returns_warning_for_malformed_tasks(self) -> None:
        with patch(
            "taskcheck.cli.read_lines",
            return_value=["- [?] Decide status"],
        ):
            exit_code = main(["tasks.md"])

        self.assertEqual(exit_code, 1)
```

The tests replace file reading so they can focus on CLI decisions.

## 🔐 Safety and Reliability Lens

CLI tools often touch real files. Treat every argument as untrusted:

- Validate that a path exists before reading.
- Avoid overwriting files unless the user explicitly asks.
- Use `Path` instead of manual string path joins.
- Print concise errors without dumping private file contents.
- Do not pass user input into shell commands.
- Return nonzero exit codes for invalid input so automation can stop safely.

## ⚠️ Common Mistakes

- Putting all business logic inside `main`.
- Calling `parse_args()` at import time.
- Returning `0` even when input was invalid.
- Printing errors to normal output instead of error output.
- Requiring the user to run the tool from the project root.
- Reading huge files into memory without considering size or streaming needs.
- Making tests depend on real local files when a fake would be clearer.

## 💡 Reminder

A professional CLI is predictable for both humans and automation.

## 🧼 Clean-Code Lens

- Use `build_parser()` so parser creation can be inspected separately.
- Keep `main()` short.
- Put parsing and summarizing logic outside the CLI module.
- Define named exit-code constants.
- Use `argv: list[str] | None = None` for testable entry points.
- Keep output stable enough that scripts can parse it.

## 🧪 Practice Tasks

1. Add a `build_parser()` function for `taskcheck`.
2. Write a `main(argv: list[str] | None = None) -> int` function.
3. Make missing files return an invalid-input exit code.
4. Write one test that patches file reading and checks the exit code.
5. Add a `--fail-on-malformed` flag that returns invalid input when malformed lines exist.

## ✅ Knowledge Check

1. Why should an installed CLI call a function instead of requiring users to run a source file?
2. Why is `argv` accepted as an optional parameter in `main`?
3. What is the difference between normal output and error output?
4. Why should malformed input return a nonzero exit code?
5. Why should file reading be separated from task parsing?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: argparse.ArgumentParser, prog, description, path argument
END

TASK 2
BEGIN
  CONSIDER: parse args, Path, read lines, summarize, return code
END

TASK 3
BEGIN
  CONSIDER: FileNotFoundError, IsADirectoryError, parser.exit, code 2
END

TASK 4
BEGIN
  CONSIDER: unittest.mock.patch, fake lines, expected exit code
END

TASK 5
BEGIN
  CONSIDER: flag action store_true, malformed count, stricter code path
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: installed command, testability, stdout stderr, automation safety, separation of concerns
END
```

## 🔗 Resources

- [Python Packaging User Guide: Creating and packaging command-line tools](https://packaging.python.org/en/latest/guides/creating-command-line-tools/)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)

## 🧭 Takeaways

- Entry points let installed packages expose normal terminal commands.
- A CLI should adapt terminal input to reusable package logic.
- Exit codes are part of the interface.
- Tests should verify behavior without relying on a user's current terminal state.
- Safe CLI tools validate paths and avoid shelling out with untrusted input.


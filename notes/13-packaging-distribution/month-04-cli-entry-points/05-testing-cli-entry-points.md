# Testing CLI Entry Points

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test CLI behavior by calling `run(argv, stdout, stderr)` directly.
- Capture output without launching a real shell.
- Check success and validation error exit codes.
- Keep tests deterministic across Windows, macOS, Linux, and CI.

## 🧠 Layman Explanation

Testing a CLI should feel like checking a vending machine with sample button presses. You do not need to rebuild the whole store every time. You press known buttons, inspect the message, and check whether the machine returns success or an error.

> Key mental model: CLI tests should exercise command behavior, not the user's personal terminal setup.

The easiest beginner pattern is to put real logic behind a `run()` function that accepts an argument list plus output streams. Tests can pass fake arguments and in-memory streams.

## 🌍 Why This Matters

Installed commands often run in automation. A small change to arguments, output, or exit codes can break documentation, scheduled tasks, or CI jobs. Testing the CLI edge protects the package before learners move into wheel building and publishing.

Direct tests also avoid risky habits. They do not need shell execution, live package installation, real user folders, or external services.

## 📚 Concept Walkthrough

| Test Target | Example Check | Why It Matters |
|---|---|---|
| Exit code | Invalid limit returns `2` | Automation can detect failure. |
| Standard output | Summary text appears | User-facing result is stable. |
| Standard error | Validation message appears | Errors are separated from data output. |
| Argument parsing | `--format json` works | Documentation matches behavior. |
| Core function | Rows are calculated correctly | Logic is tested without CLI noise. |

## 💻 Code Example

This example uses `unittest` and `io.StringIO` to test a CLI without starting a subprocess.

```python
from __future__ import annotations

import argparse
import io
import json
import sys
import unittest
from typing import TextIO


TICKETS = (
    {"team": "billing", "open": 4},
    {"team": "platform", "open": 7},
    {"team": "support", "open": 2},
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ticket-report", color=False)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--limit", type=int, default=3)
    return parser


def select_rows(limit: int) -> list[dict[str, int | str]]:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    return list(TICKETS[:limit])


def write_report(rows: list[dict[str, int | str]], report_format: str, stdout: TextIO) -> None:
    if report_format == "json":
        print(json.dumps(rows, sort_keys=True), file=stdout)
        return
    for row in rows:
        print(f"{row['team']}: {row['open']} open", file=stdout)


def run(argv: list[str] | None = None, *, stdout: TextIO = sys.stdout, stderr: TextIO = sys.stderr) -> int:
    args = build_parser().parse_args(argv)
    try:
        rows = select_rows(args.limit)
    except ValueError as error:
        print(f"error: {error}", file=stderr)
        return 2
    write_report(rows, args.format, stdout)
    return 0


class CliTests(unittest.TestCase):
    def test_text_output_uses_limit(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = run(["--limit", "2"], stdout=stdout, stderr=stderr)
        self.assertEqual(exit_code, 0)
        self.assertIn("billing: 4 open", stdout.getvalue())
        self.assertNotIn("support", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_json_output_is_machine_readable(self) -> None:
        stdout = io.StringIO()
        exit_code = run(["--format", "json", "--limit", "1"], stdout=stdout, stderr=io.StringIO())
        self.assertEqual(exit_code, 0)
        parsed = json.loads(stdout.getvalue())
        self.assertEqual(parsed[0]["team"], "billing")

    def test_invalid_limit_returns_validation_error(self) -> None:
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = run(["--limit", "0"], stdout=stdout, stderr=stderr)
        self.assertEqual(exit_code, 2)
        self.assertEqual(stdout.getvalue(), "")
        self.assertIn("limit must be at least 1", stderr.getvalue())


if __name__ == "__main__":
    raise SystemExit(unittest.main())
```

## ⚠️ Common Mistakes

- Testing only helper functions and never checking command-facing behavior.
- Launching a shell when a direct function call would test the same behavior.
- Mixing validation errors into standard output where data output belongs.
- Asserting exact absolute paths from the developer's machine.
- Forgetting that parser errors may raise `SystemExit`.

## 💡 Reminder

Good CLI tests are boring and repeatable. They call known inputs and check known outputs.

## 🧼 Clean-Code Lens

- Accept `argv`, `stdout`, and `stderr` as injectable edges.
- Keep formatting logic separate from parsing.
- Assert exit codes and important output, not unrelated terminal details.
- Prefer fictional local data in beginner tests.

## 🧪 Practice Tasks

1. Add a test for the default text output with no arguments.
2. Add a test that `--format xml` causes parser failure.
3. Add a pure test for `select_rows(2)`.
4. Add a user-facing error message for an empty ticket dataset.

## ✅ Knowledge Check

1. Why do these tests use `StringIO`?
2. Why is standard error useful for validation messages?
3. What does exit code `2` represent in this lesson?
4. Why is direct function testing safer than shell execution for beginner examples?
5. Which behavior should be tested before a CLI becomes installable?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CALL: run with empty argument list
  ASSERT: exit code zero and expected teams
END

TASK 2
BEGIN
  CALL: run with invalid choice
  EXPECT: parser SystemExit
END

TASK 3
BEGIN
  CALL: select_rows
  ASSERT: list length and first team
END

TASK 4
BEGIN
  DETECT: no rows
  REPORT: friendly message
  KEEP: deterministic output
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `io` documentation](https://docs.python.org/3.14/library/io.html)
- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [PyPA Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)

## 🧭 Takeaways

- Test command behavior before packaging the command.
- `run(argv, stdout, stderr)` makes CLI tests deterministic.
- Exit codes and output streams are part of the public interface.
- Beginner packaging tests should avoid shell, network, and installation side effects.

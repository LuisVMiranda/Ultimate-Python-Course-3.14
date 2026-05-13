# Testing Command-Line Interfaces Without Shell Surprises

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why CLI tests should usually avoid shell execution.
- Build an `argparse` parser that is easy to test.
- Test parsed options directly.
- Test `main(arguments)` without using global command-line state.
- Capture printed output with pytest's `capsys`.

## 🧠 Layman Explanation

A command-line interface is the front desk of a program. People hand it words like `--dry-run` or `--limit 10`, and the program decides what work to do.

You can test that front desk without opening a real terminal command. Instead of asking the operating system to run a shell command, call your parser and `main()` function with a list of arguments.

> Key mental model: test the CLI contract as a Python function before involving the operating system.

## 🌍 Why This Matters

Shell-based tests can be useful later, but they are slower and easier to make brittle. Beginner CLI tests should first protect the parser, options, return codes, and printed summaries.

| CLI Concern | Safer First Test |
|---|---|
| Required arguments | Call `parse_args(["--folder", "..."])`. |
| Flags | Assert parsed booleans and defaults. |
| Exit code | Assert `main([...]) == 0` or another integer. |
| Output | Use `capsys` instead of reading a terminal window. |

## 📚 Concept Walkthrough

A testable CLI usually has this shape:

| Function | Responsibility |
|---|---|
| `build_parser()` | Define arguments and help text. |
| `plan_work()` | Decide what would happen. |
| `main(arguments)` | Connect parsed arguments to behavior and return an exit code. |
| `if __name__ == "__main__"` | Use real command-line arguments only at the edge. |

This pattern avoids hidden dependence on `sys.argv` inside your business logic.

## 💻 Code Example: Test A CLI Function Directly

Save this as `test_cli_contract.py`. Run it with `python test_cli_contract.py` or `pytest test_cli_contract.py`.

```python
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import pytest


@dataclass(frozen=True)
class CleanupPlan:
    folder: Path
    pattern: str
    dry_run: bool
    max_files: int


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Preview a fictional cleanup job.")
    parser.add_argument("--folder", required=True, type=Path)
    parser.add_argument("--pattern", default="*.tmp")
    parser.add_argument("--max-files", type=int, default=10)
    parser.add_argument("--apply", action="store_true", help="Apply the cleanup instead of previewing.")
    return parser


def build_plan(namespace: argparse.Namespace) -> CleanupPlan:
    if namespace.max_files < 1:
        raise ValueError("max-files must be at least 1")
    return CleanupPlan(
        folder=namespace.folder,
        pattern=namespace.pattern,
        dry_run=not namespace.apply,
        max_files=namespace.max_files,
    )


def describe_plan(plan: CleanupPlan) -> str:
    mode = "DRY RUN" if plan.dry_run else "APPLY"
    return f"{mode}: scan {plan.folder.name} for {plan.pattern} up to {plan.max_files} file(s)"


def main(arguments: list[str]) -> int:
    parser = build_parser()
    namespace = parser.parse_args(arguments)
    try:
        plan = build_plan(namespace)
    except ValueError as error:
        print(f"error: {error}")
        return 2
    print(describe_plan(plan))
    return 0


def test_parser_defaults_to_dry_run() -> None:
    namespace = build_parser().parse_args(["--folder", "downloads"])
    plan = build_plan(namespace)

    assert plan == CleanupPlan(Path("downloads"), "*.tmp", True, 10)


def test_parser_apply_flag_switches_mode() -> None:
    namespace = build_parser().parse_args(
        ["--folder", "downloads", "--pattern", "*.log", "--max-files", "3", "--apply"]
    )
    plan = build_plan(namespace)

    assert plan.pattern == "*.log"
    assert plan.max_files == 3
    assert plan.dry_run is False


def test_main_prints_preview_summary(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--folder", "downloads", "--pattern", "*.csv"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "DRY RUN" in captured.out
    assert "downloads" in captured.out


def test_main_returns_error_for_invalid_limit(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main(["--folder", "downloads", "--max-files", "0"])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "max-files must be at least 1" in captured.out


def test_parser_rejects_missing_required_folder() -> None:
    with pytest.raises(SystemExit) as error:
        build_parser().parse_args([])

    assert error.value.code == 2


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

This example does not run `subprocess`, does not call a shell, and does not delete anything. It tests the CLI promise as Python behavior.

## ⚠️ Common Mistakes

- Putting all CLI work directly under `if __name__ == "__main__"`.
- Reading `sys.argv` from deep inside business functions.
- Testing only parser success and never parser failure.
- Calling shell commands in beginner tests when a function call is enough.
- Returning unclear exit codes from `main()`.

## 💡 Reminder

Design the CLI so tests can pass an argument list directly.

## 🧼 Clean-Code Lens

- Keep `build_parser()` separate from `main()`.
- Convert parsed arguments into a small domain object.
- Return integer exit codes from `main()`.
- Print concise summaries that do not expose sensitive full paths.
- Save subprocess-based smoke tests for later when you truly need process-level coverage.

## 🧪 Practice Tasks

1. Add a `--include-hidden` flag and test its default.
2. Add a test for `--max-files 1`.
3. Add a test for a custom pattern.
4. Change `describe_plan()` so it avoids printing full paths and update the tests.
5. Write a review note explaining when a subprocess smoke test might become useful.

## ✅ Knowledge Check

1. Why is `main(arguments)` easier to test than code that reads `sys.argv` directly?
2. What does `argparse` do when a required argument is missing?
3. Why does the invalid limit test assert the exit code?
4. What does `capsys` capture?
5. Why should beginner CLI tests avoid shell execution when possible?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: include-hidden flag, max-files edge, custom pattern
  UPDATE: summary privacy
  REVIEW: process smoke test boundary
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: injected arguments, SystemExit, command contract, stdout/stderr capture, safer function call
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official pytest documentation: capturing stdout/stderr](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html)

## 🧭 Takeaways

- A testable CLI accepts arguments as a list.
- Parser tests and command-behavior tests protect different parts of the interface.
- Captured output tests are safer than manual terminal inspection.
- Shell execution is a later integration boundary, not the first testing tool.

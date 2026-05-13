# 05 - Testing, Documenting, and Reviewing CLI Tools

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test parser behavior without starting a separate shell.
- Test command handlers with explicit argument lists.
- Document commands with examples that can be copied safely.
- Review CLI tools for usability, safety, and maintainability.
- Choose what belongs in automated tests versus a manual smoke test.

## 🧠 Layman Explanation

Testing a CLI is like checking both the order form and the kitchen. The parser is the order form: did the user ask correctly? The core functions are the kitchen: does the tool actually prepare the right result?

You do not need to test every terminal feature through a real shell first. Start by testing normal Python functions. Then add a small smoke test for the final command behavior.

> Key mental model: test the contract at the parser boundary and the behavior in normal functions.

## 🌍 Why This Matters

CLI tools become dangerous when they are easy to run but hard to verify. A teammate may copy a command from a README, schedule it overnight, or use it on a folder with important files. Tests and documentation reduce that risk.

Good CLI documentation is also a form of quality control. If the usage examples are confusing, the command design probably needs work.

## 📚 Concept Walkthrough

| Evidence Type | What It Checks | Example |
|---|---|---|
| Parser unit test | Argument contract | `--format json` becomes `args.format == "json"` |
| Core logic test | Real behavior | file counts or report text |
| Handler test | Command routing | `main(["scan", "folder"])` returns `0` |
| Help review | User clarity | `--help` explains required inputs |
| Manual smoke test | End-to-end confidence | run the documented command once |

Use the cheapest reliable test for each behavior. Do not make every test launch a subprocess if a normal function call proves the same thing.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import unittest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="taskcli",
        description="Preview task names.",
        allow_abbrev=False,
        color=False,
    )
    parser.add_argument("names", nargs="+")
    parser.add_argument("--uppercase", action="store_true")
    return parser


def render_tasks(names: list[str], uppercase: bool) -> str:
    cleaned = [name.strip() for name in names if name.strip()]
    if uppercase:
        cleaned = [name.upper() for name in cleaned]
    return "\n".join(f"- {name}" for name in cleaned)


def main(arguments: list[str]) -> int:
    args = build_parser().parse_args(arguments)
    print(render_tasks(args.names, args.uppercase))
    return 0


class TaskCliTests(unittest.TestCase):
    def test_parser_accepts_uppercase_flag(self) -> None:
        args = build_parser().parse_args(["review", "--uppercase"])
        self.assertEqual(["review"], args.names)
        self.assertTrue(args.uppercase)

    def test_render_tasks_filters_empty_values(self) -> None:
        result = render_tasks([" review ", "", "ship"], uppercase=False)
        self.assertEqual("- review\n- ship", result)

    def test_render_tasks_can_uppercase(self) -> None:
        result = render_tasks(["review"], uppercase=True)
        self.assertEqual("- REVIEW", result)

    def test_main_returns_success_for_valid_arguments(self) -> None:
        self.assertEqual(0, main(["review"]))


if __name__ == "__main__":
    unittest.main()
```

The tests do not need a separate process because `main()` accepts an argument list. This keeps verification fast and makes failures easier to diagnose.

## ⚠️ Common Mistakes

- Only testing by manually typing commands.
- Only testing the parser and never testing the real behavior.
- Writing README examples that change files without a preview step.
- Forgetting to document exit codes.
- Treating help text as less important than code.
- Hiding validation failures behind broad `except Exception` blocks.

## 💡 Reminder

Every documented command should be safe to copy in the situation you describe.

## 🧼 Clean-Code Lens

- Make `main(arguments: list[str]) -> int` testable.
- Test parser choices, defaults, and important validation failures.
- Test pure output functions separately from printing.
- Document dry-run and write modes clearly.
- Include examples for success and common mistakes.
- Review error messages for clarity and privacy.

## 🧪 Practice Tasks

1. Write tests for a parser with `--format text/json`.
2. Write a test for invalid mode handling.
3. Draft README usage examples for preview and write modes.
4. Add an exit-code table to a CLI README.
5. Create a manual smoke-test checklist for a file-report CLI.

## ✅ Knowledge Check

1. Why should `main()` accept an argument list in testable CLI code?
2. What is the difference between parser tests and core logic tests?
3. Why should documentation mention exit codes?
4. Why should write-mode examples be separated from preview examples?
5. What should a manual smoke test check after unit tests pass?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: no live terminal dependency, contract vs behavior, automation callers, destructive clarity, end-to-end run
END

PRACTICE
BEGIN
  COVER: defaults, choices, invalid input, dry run, write mode, exit codes
  REVIEW: copyable commands, private paths, expected outputs
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `sys` documentation](https://docs.python.org/3.14/library/sys.html)

## 🧭 Takeaways

- Test parser contracts and core behavior separately.
- A list-based `main()` makes CLI code easier to verify.
- Documentation is part of the interface.
- Safe examples reduce copy-paste accidents.
- Manual smoke tests should confirm the full user path after automated tests pass.

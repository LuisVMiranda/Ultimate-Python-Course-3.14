# Entry-Point And CLI Behavior Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a console-script entry point promises.
- Test CLI behavior through a callable function without shell execution.
- Separate argument parsing, business logic, output, and exit codes.
- Identify entry-point mistakes before packaging or publishing.

## 🧠 Layman Explanation

A CLI entry point is a front door. When a user types a command, packaging metadata points that command to a Python callable. The callable should parse arguments, do useful work, write clear output, and return a meaningful exit code.

> Key mental model: test the function behind the command before trusting the command wrapper.

This course does not run shell commands from lesson Python code. Instead, learners test the function that an entry point would call. That keeps examples deterministic, local, and safe.

## 🌍 Why This Matters

Many packaged Python tools are used as commands in terminals, CI jobs, scheduled tasks, and developer workflows. A package may import correctly but still fail as a CLI because the entry-point target is wrong, the function needs global state, arguments are hard-coded, or errors print confusing output.

Testing the callable directly is a clean first layer. Later release workflows can add installed CLI smoke tests in a controlled environment.

## 📚 Concept Walkthrough

| CLI Concern | Good Habit | Risk If Ignored |
|---|---|---|
| Callable target | Use `module:function` shape | Entry point cannot load |
| Arguments | Accept `argv` as data | Tests need real shell commands |
| Output | Inject a writer | Tests depend on console capture |
| Exit code | Return `0` or nonzero | Automation cannot detect failure |
| Business logic | Keep separate from parsing | CLI code becomes hard to test |

## 💻 Code Example

This example models an entry-point function named `main`. It accepts `argv` and a writer so tests can call it directly.

```python
from collections.abc import Callable
import argparse
import io
import unittest


def normalize_project_name(name: str) -> str:
    cleaned = name.strip().lower().replace("_", "-")
    return "-".join(part for part in cleaned.split("-") if part)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="package-check")
    parser.add_argument("name", help="Distribution package name to normalize.")
    return parser


def main(argv: list[str] | None = None, writer: Callable[[str], object] = print) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    normalized = normalize_project_name(args.name)
    if not normalized:
        writer("Package name cannot be empty.")
        return 2
    writer(normalized)
    return 0


class EntryPointTests(unittest.TestCase):
    def test_main_normalizes_underscores(self) -> None:
        output = io.StringIO()
        code = main(["Ledger_Tools"], writer=lambda text: output.write(text + "\n"))
        self.assertEqual(0, code)
        self.assertEqual("ledger-tools", output.getvalue().strip())

    def test_main_rejects_blank_name(self) -> None:
        output = io.StringIO()
        code = main(["   "], writer=lambda text: output.write(text + "\n"))
        self.assertEqual(2, code)
        self.assertIn("cannot be empty", output.getvalue())


if __name__ == "__main__":
    unittest.main()
```

The test calls `main()` directly. A packaged project would also verify that metadata points the command to the right target, such as `package_check.cli:main`, before later installed CLI testing.

## ⚠️ Common Mistakes

- Putting important behavior only inside `if __name__ == "__main__"`.
- Calling `sys.exit()` deep inside business logic.
- Reading from real command-line arguments when a test could pass `argv`.
- Printing directly everywhere instead of injecting output for tests.
- Treating callable tests as a full substitute for installed command tests.

## 💡 Reminder

The entry-point callable should be boring to test. If testing it requires a real terminal, hidden files, or live services, the CLI design is too tangled.

## 🧼 Clean-Code Lens

- Keep parser construction in a small function.
- Keep business logic separate from argument parsing.
- Pass `argv` explicitly in tests.
- Return exit codes instead of raising uncontrolled exits.
- Inject output writers for deterministic assertions.

## 🧪 Practice Tasks

1. Add a `--uppercase` option and test its output.
2. Add a test for multiple consecutive dashes in the input name.
3. Write the metadata string that would point a command to `package_check.cli:main`.
4. Explain why direct callable tests are faster than shell-based tests.
5. List one installed CLI behavior this example does not prove.

## ✅ Knowledge Check

1. What does a console-script entry point connect?
2. Why should `main()` accept `argv`?
3. Why does the example inject `writer`?
4. Why should CLI functions return exit codes?
5. What deeper CLI test remains after these callable tests pass?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: command name, module:function target, callable
END

QUESTION 2
BEGIN
  CONSIDER: deterministic tests, no real shell, controlled arguments
END

QUESTION 3
BEGIN
  CONSIDER: output capture, assertions, no console dependency
END

QUESTION 4
BEGIN
  CONSIDER: automation, success, failure, CI interpretation
END

QUESTION 5
BEGIN
  CONSIDER: installed wrapper, PATH, package metadata, clean environment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)
- [Python Packaging User Guide: Creating command-line tools](https://packaging.python.org/en/latest/guides/creating-command-line-tools/)

## 🧭 Takeaways

- Test the callable behind a CLI command before relying on packaging wrappers.
- Good CLI design separates parsing, logic, output, and exit codes.
- Direct callable tests are a first layer; installed command tests still matter later.


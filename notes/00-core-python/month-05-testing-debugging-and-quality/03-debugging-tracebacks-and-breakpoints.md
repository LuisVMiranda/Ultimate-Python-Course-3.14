# 03 - Debugging Tracebacks and Breakpoints

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read a Python traceback from bottom to top.
- Reproduce a bug with the smallest useful input.
- Use `breakpoint()` and `pdb` to inspect values.
- Add assertions that document internal assumptions.
- Avoid unsafe debugging habits with private data, files, and production systems.

## 🧠 Layman Explanation

Debugging is detective work. A traceback is the trail of footprints that shows where Python walked before it tripped.

The last line usually tells you the kind of problem. The lines above it show the route through the code. Your job is to find the first wrong assumption, not to panic at the whole stack.

> Mental model: a traceback is a map, not a scolding.

## 🌍 Why This Matters

Every developer writes broken code. Professional debugging is not about guessing faster. It is about reducing the problem until the cause is visible.

In real projects, debugging helps you:

- Understand failures reported by tests.
- Investigate user bug reports.
- Diagnose malformed files and bad input.
- Find incorrect assumptions before they spread.
- Avoid risky quick fixes that hide the real issue.

Python 3.14 continues Python's focus on developer-friendly diagnostics, including modern `pdb` support and a safer external debugger interface for advanced production situations. In this beginner course, use local debugging first and treat running processes carefully.

## 📚 Concept Walkthrough

| Tool | Plain Meaning | Practical Use |
|---|---|---|
| Traceback | Path to the error | Find file, line, and exception |
| Exception type | Category of failure | `ValueError`, `KeyError`, `TypeError` |
| Minimal reproduction | Smallest input that still fails | One malformed log line |
| Breakpoint | Pause point for inspection | Check variables before a branch |
| Assertion | Internal assumption check | `assert total >= 0` |
| Post-mortem debugging | Inspect after a crash | Use `pdb.pm()` interactively |

## 💻 Code Example

This buggy parser expects log lines shaped like `LEVEL|message`. One test exposes a failure.

```python
import unittest


def parse_simple_log_line(line: str) -> tuple[str, str]:
    level, message = line.split("|")
    return level.strip().upper(), message.strip()


class ParseSimpleLogLineTests(unittest.TestCase):
    def test_rejects_line_without_separator(self) -> None:
        with self.assertRaises(ValueError):
            parse_simple_log_line("ERROR missing separator")


if __name__ == "__main__":
    unittest.main()
```

This test passes because `split("|")` raises `ValueError` when the separator is missing. But the function still has a hidden bug: it also raises `ValueError` if the message itself contains `|`.

```python
def parse_simple_log_line(line: str) -> tuple[str, str]:
    level, message = line.split("|", maxsplit=1)

    cleaned_level = level.strip().upper()
    cleaned_message = message.strip()
    if cleaned_level not in {"INFO", "WARNING", "ERROR"}:
        raise ValueError(f"Unknown log level: {cleaned_level}")
    if not cleaned_message:
        raise ValueError("Log message is required.")
    return cleaned_level, cleaned_message
```

The fix uses `maxsplit=1` and adds explicit validation so errors are intentional.

## 🧭 Reading Tracebacks

| Traceback Part | What To Ask |
|---|---|
| Last line | What exception happened? |
| File and line | Which line failed? |
| Function names | How did execution get there? |
| Error message | What value or operation was invalid? |
| Repeated frames | Is recursion or repeated calling involved? |

Read the last line first, then move upward to the first line of your code that caused the failure.

## 🪲 Using `breakpoint()`

`breakpoint()` pauses the program and opens the debugger.

```python
def parse_simple_log_line(line: str) -> tuple[str, str]:
    breakpoint()
    level, message = line.split("|", maxsplit=1)
    return level.strip().upper(), message.strip()
```

At the `(Pdb)` prompt, useful beginner commands include:

| Command | Meaning |
|---|---|
| `p line` | Print the value of `line` |
| `n` | Run the next line |
| `s` | Step into a function call |
| `c` | Continue running |
| `q` | Quit the debugger |

Remove `breakpoint()` before committing or sharing beginner projects.

## 🧪 Assertions as Internal Checks

An assertion is not user input validation. It is a check for a condition that should already be true inside your own code.

```python
def percentage(part: int, whole: int) -> float:
    if whole <= 0:
        raise ValueError("whole must be positive")

    assert part >= 0, "part should already be non-negative"
    return part / whole * 100
```

Use exceptions for external input. Use assertions sparingly for internal assumptions you want to catch during development.

## 🔐 Debugging Safety

| Risk | Safer Habit |
|---|---|
| Printing secrets | Redact tokens, passwords, and private records |
| Debugging real customer logs | Use sanitized samples |
| Leaving breakpoints in code | Search before final review |
| Attaching to live processes casually | Prefer local reproduction first |
| Catching every exception | Catch specific errors and preserve context |
| Editing files while debugging | Use copies or temporary directories |

Debugging tools are powerful. Treat private data and running systems with care.

## ⚠️ Common Mistakes

- Reading only the first line of a traceback.
- Changing multiple things before rerunning the failing case.
- Debugging with huge input instead of a minimal reproduction.
- Using `print()` statements that expose private data.
- Leaving `breakpoint()` in finished code.
- Using `assert` to validate user input.
- Catching `Exception` and hiding the original cause.

## 💡 Reminder

Debug one confirmed failure at a time: reproduce it, inspect it, fix it, test it.

## 🧼 Clean-Code Lens

- Make parsing functions small enough to test directly.
- Raise clear exceptions for invalid external data.
- Preserve exception context with `raise NewError(...) from error` when wrapping errors.
- Keep sample data sanitized and realistic.
- Remove temporary debugging code after the fix.
- Add a regression test for the bug you just diagnosed.

## 🧪 Practice Tasks

1. Create a failing test for `parse_simple_log_line("ERROR|disk|full")`.
2. Fix the parser with `maxsplit=1`.
3. Add a test for an unknown level such as `"TRACE|hello"`.
4. Add a temporary `breakpoint()` and inspect the `line` value, then remove it.
5. Write a regression test name for a bug where empty messages were accepted.

## ✅ Knowledge Check

1. Which part of a traceback should you usually read first?
2. Why is a minimal reproduction useful?
3. What is the difference between validation and an assertion?
4. Why should private data be sanitized before debugging?
5. What should you do after fixing a reproduced bug?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: separator inside message, expected message keeps pipe
END

TASK 2
BEGIN
  CONSIDER: split maxsplit, level, message
END

TASK 3
BEGIN
  CONSIDER: allowed set, ValueError, unknown level
END

TASK 4
BEGIN
  CONSIDER: p line, next, quit, remove breakpoint
END

TASK 5
BEGIN
  CONSIDER: test_empty_message_is_rejected, regression behavior
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: last line, isolate cause, external vs internal, privacy, regression test
END
```

## 🔗 Resources

- [Python 3.14 `pdb` documentation](https://docs.python.org/3.14/library/pdb.html)
- [Python 3.14 `traceback` documentation](https://docs.python.org/3.14/library/traceback.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [What’s New in Python 3.14: safe external debugger interface](https://docs.python.org/3.14/whatsnew/3.14.html#pep-768-safe-external-debugger-interface)

## 🧭 Takeaways

- Tracebacks show the route to an error.
- Minimal reproductions make bugs easier to reason about.
- `breakpoint()` and `pdb` help inspect real values.
- Assertions document internal assumptions, not user-facing validation.
- A fixed bug deserves a regression test.


# 01 - Exception Boundaries and Failure Policy

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain exception handling in everyday language.
- Decide where a program should handle an error and where it should fail clearly.
- Use `try`, `except`, `else`, and `finally` without hiding unrelated bugs.
- Write narrow exception handlers around risky boundaries.
- Describe a simple failure policy for scripts and small applications.
- Translate low-level exceptions into safe application-level messages with `raise ... from ...`.
- Explain why `KeyboardInterrupt` and `SystemExit` should usually stay visible.

## 🧠 Layman Explanation

An exception is like a machine stopping with a warning light. The light does not mean the machine is evil. It means something happened that the normal path cannot continue through.

Good error handling is not pretending every warning light is fine. Good error handling is knowing which problems the program can fix, which ones need a clear message, and which ones should stop the run before damage spreads.

> Mental model: handle the errors you understand; let unknown errors stay visible.

## 🌍 Why This Matters

Professional programs meet messy reality:

- Files are missing.
- JSON is malformed.
- Users type invalid values.
- Network calls time out.
- Permissions fail.
- Data is incomplete.

If a program crashes with no context, users cannot recover. If a program catches everything and continues, it can produce wrong data. The job-ready skill is choosing the boundary where an error becomes a useful decision.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Exception | A runtime problem Python reports | Missing file, bad number, timeout |
| `try` | Risky work starts here | Read a file or parse text |
| `except` | Handle one expected problem | Recover from `ValueError` |
| `else` | Run only when no exception happened | Use parsed data safely |
| `finally` | Always run cleanup | Close resources or record timing |
| Failure policy | Decision about what to do when things fail | Retry, skip, stop, or fall back |

Python exceptions include a type and a message. The type helps code decide whether it knows how to handle the situation.

## 🧭 Handle, Translate, Or Stop

Not every error decision is "catch it" or "crash." Professional code usually has three moves:

| Move | What It Means | Good Example |
|---|---|---|
| Handle | The current function can fix or reject the problem safely | Reject one malformed CSV row |
| Translate | The current function cannot finish, but it can raise a clearer domain error | Turn `FileNotFoundError` into `ConfigLoadError` |
| Stop | Continuing would hide damage or create unsafe output | Stop when invoice totals no longer balance |

The useful question is not "can I catch this?" The useful question is "what can this boundary prove and communicate honestly?"

## 💻 Code Example

```python
def parse_quantity(raw_value: str) -> int | None:
    try:
        quantity = int(raw_value)
    except ValueError:
        return None

    if quantity < 0:
        return None

    return quantity
```

This function handles exactly one expected failure: text that cannot become an integer. It does not catch every possible exception.

## 🧾 Realistic Example: Import Row Policy

Imagine an operations script that imports rows from a vendor export. One bad row should not always stop the full import, but the program must count it honestly.

```python
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True, slots=True)
class ImportItem:
    sku: str
    quantity: int
    unit_price: Decimal


def parse_import_row(row: dict[str, str]) -> ImportItem | None:
    sku = row.get("sku", "").strip().upper()
    if not sku:
        return None

    try:
        quantity = int(row.get("quantity", ""))
        unit_price = Decimal(row.get("unit_price", ""))
    except (ValueError, InvalidOperation):
        return None

    if quantity <= 0 or unit_price < Decimal("0"):
        return None

    return ImportItem(sku=sku, quantity=quantity, unit_price=unit_price)
```

The parser returns `None` for rejected rows because the caller can count skipped rows. This is a policy choice. In a banking ledger, the better policy might be to stop the whole import.

## 🚧 Boundary Choices

| Boundary | Good Local Handling | Better To Let Fail |
|---|---|---|
| User input | Invalid number, blank field | Programming mistakes |
| File loading | Missing optional config | Corrupt required schema |
| Network call | Timeout, temporary service error | Bad code path or wrong data type |
| Data import | Malformed optional row | Money totals that no longer balance |
| Cleanup | Missing cache file | Permission errors hiding data loss |

The handler should live close to the place that can make a useful decision.

## 🧭 Designing A Failure Policy

A failure policy is a short agreement about what the program will do when something goes wrong. It should be written before the `try` block grows, because the policy tells you whether the code should retry, skip, stop, or fall back.

| Question | Example Answer | Code Impact |
|---|---|---|
| What failed? | A vendor row has a missing quantity | Reject that row, not the whole import |
| Can the program recover safely? | The row is optional and can be reported | Return a structured rejection reason |
| Would continuing hide damage? | A total no longer matches the invoice | Raise an exception and stop |
| What evidence is needed? | Row number, field name, category | Store safe metadata, not raw private records |
| Who needs the message? | User, operator, developer, audit reviewer | Choose message detail and log level carefully |

For a small script, this policy may be a paragraph in the README. For a team project, it may become an error-handling section in the design document. The important habit is the same: decide what counts as safe recovery before the program starts hiding failures.

> Professional rule: recovery is only recovery when the program can prove what happened and label the result honestly.

## 💻 Policy Example: Structured Rejections

Returning `None` is simple, but it can lose evidence. When a caller needs to report counts and reasons, return a small structured result instead.

```python
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True, slots=True)
class ImportItem:
    sku: str
    quantity: int
    unit_price: Decimal


@dataclass(frozen=True, slots=True)
class RowRejection:
    row_number: int
    reason: str


@dataclass(frozen=True, slots=True)
class RowParseResult:
    item: ImportItem | None
    rejection: RowRejection | None


def reject(row_number: int, reason: str) -> RowParseResult:
    return RowParseResult(item=None, rejection=RowRejection(row_number, reason))


def parse_import_row(row: dict[str, str], row_number: int) -> RowParseResult:
    sku = row.get("sku", "").strip().upper()
    if not sku:
        return reject(row_number, "missing sku")

    try:
        quantity = int(row.get("quantity", ""))
        unit_price = Decimal(row.get("unit_price", ""))
    except (ValueError, InvalidOperation):
        return reject(row_number, "invalid quantity or price")

    if quantity <= 0:
        return reject(row_number, "quantity must be positive")
    if unit_price < Decimal("0"):
        return reject(row_number, "unit price cannot be negative")

    return RowParseResult(
        item=ImportItem(sku=sku, quantity=quantity, unit_price=unit_price),
        rejection=None,
    )
```

This example still avoids raising exceptions for ordinary invalid vendor data. The difference is that the caller can now build an honest summary such as "997 rows imported, 3 rejected" without printing the private row contents.

## 💻 Translating Exceptions At Application Boundaries

Sometimes a lower-level exception is technically correct but not helpful enough for the rest of the program. In that case, translate it at the boundary that understands the business meaning.

```python
from pathlib import Path


class ConfigLoadError(Exception):
    """Raised when application configuration cannot be loaded safely."""


def load_required_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError as error:
        raise ConfigLoadError(f"Required file is missing: {path.name}") from error
    except PermissionError as error:
        raise ConfigLoadError(f"Required file is not readable: {path.name}") from error
```

The new exception is not "more correct" than `FileNotFoundError`. It is more useful for the caller because it says which application boundary failed: configuration loading. The `from error` part preserves the original cause for developers and debugging tools.

## 🔎 Exception Hierarchy Judgment

Python's exception hierarchy matters because `except` clauses match subclasses. A broad handler placed first can steal failures that a more specific handler should handle.

Both `FileNotFoundError` and `PermissionError` are `OSError` subclasses, but they deserve different user guidance. Missing files often mean "check the path or create the file." Permission failures may mean "stop and fix access rights." Lumping them together too early can make the next action unclear.

Use broader exception categories only at boundaries that truly have one shared policy. For example, a top-level CLI may convert several application errors into exit code `1`, while lower-level functions should keep the categories precise.

## 💻 Top-Level CLI Boundary

Top-level command-line code usually has a different job from helper functions. Helpers should keep categories precise. The top-level boundary should convert known application failures into stable user-facing output and exit codes.

```python
from pathlib import Path
import sys


def run_report(config_path: Path) -> int:
    config_text = load_required_text(config_path)
    print(f"Loaded {len(config_text.splitlines())} config lines.")
    return 0


def main() -> int:
    try:
        return run_report(Path("settings.toml"))
    except ConfigLoadError as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
```

This boundary catches only the application-level error it understands. It does not catch `KeyboardInterrupt`, `SystemExit`, or unrelated programmer bugs. That keeps cancellation, normal exit behavior, and unexpected defects visible.

## 🛑 What Not To Catch

Python distinguishes between ordinary application exceptions and exceptions that usually mean the interpreter should stop.

| Exception Family | Usual Meaning | Typical Policy |
|---|---|---|
| `Exception` subclasses | Ordinary runtime failures | Handle only the categories you understand |
| `KeyboardInterrupt` | User requested interruption | Usually let the program stop quickly |
| `SystemExit` | Program is exiting intentionally | Usually let it propagate |
| `BaseException` | Root of all exception types | Rarely catch directly |

`except Exception` is already broad. `except BaseException` is broader still and can accidentally swallow cancellation and normal exit behavior. In most beginner and professional scripts, that is the wrong tradeoff.

> Boundary rule: if the user pressed Ctrl+C or the program is already exiting on purpose, do not trap that event unless you have a very specific cleanup requirement.

## 🧹 `else` And `finally` With Discipline

`else` keeps success-only work outside the risky `try` block. `finally` is for cleanup, but it must not quietly discard real failures.

```python
from pathlib import Path


def load_quantity_from_file(path: Path) -> int:
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise ConfigLoadError(f"Could not read {path.name}") from error
    else:
        return int(raw_text.strip())
```

In this example, `else` ensures that `int(raw_text.strip())` is not accidentally handled as if it were a file-read problem. That produces clearer debugging evidence.

Python 3.14 also tightened a common `finally` footgun: the compiler now emits a `SyntaxWarning` when `return`, `break`, or `continue` appears inside a `finally` block, because those statements can discard a saved exception. Treat that warning as a design review signal, not as something to ignore.

## 🧪 Testing Failure Boundaries

Error handling is not finished until at least one test proves the failure policy. A useful test names the boundary and the expected decision.

```python
import unittest


class ImportRowPolicyTests(unittest.TestCase):
    def test_missing_sku_is_rejected_with_safe_reason(self) -> None:
        result = parse_import_row(
            {"sku": "", "quantity": "2", "unit_price": "9.50"},
            row_number=7,
        )

        self.assertIsNone(result.item)
        self.assertIsNotNone(result.rejection)
        self.assertEqual(result.rejection.row_number, 7)
        self.assertEqual(result.rejection.reason, "missing sku")
```

This test does not inspect private raw records. It checks the public behavior: the row is rejected, the row number is preserved, and the reason is safe to report.

Good failure-boundary tests usually cover:

- one expected invalid input;
- one case that must stop instead of skip;
- one message-safety check;
- one summary count or structured reason;
- one unexpected error that is not swallowed.

## 🧪 Testing Exception Translation And Exit Policy

When a lesson reaches application boundaries, tests should prove not only rejection behavior but also exception translation behavior.

```python
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class ConfigBoundaryTests(unittest.TestCase):
    def test_missing_config_becomes_application_error(self) -> None:
        with TemporaryDirectory() as temporary_directory:
            missing_path = Path(temporary_directory) / "settings.toml"

            with self.assertRaises(ConfigLoadError) as captured:
                load_required_text(missing_path)

        self.assertIn("settings.toml", str(captured.exception))
        self.assertIsInstance(captured.exception.__cause__, FileNotFoundError)
```

This kind of test proves three professional behaviors at once:

- the boundary translated the low-level failure into an application-level error;
- the user-facing message stayed short and file-name safe;
- the original cause is still attached for debugging through `__cause__`.

## 📋 Review Rubric

Use this rubric when reviewing your own exception handling.

| Level | Evidence |
|---|---|
| Needs work | Broad `except Exception` blocks hide bugs or continue after unknown failures. |
| Acceptable | Handlers catch specific exceptions and produce clear messages for expected failures. |
| Professional | Recovery decisions are documented, counted, tested, and safe for private data. |
| Advanced | Failure categories align with business risk, audit evidence, and later observability needs. |

If a handler cannot explain its recovery policy in one sentence, the code probably needs a smaller boundary or a clearer exception type.

## 🔐 Safety And Reliability Lens

Error handling can become a security problem when it leaks too much information or hides too much truth.

- Do not print full private paths in user-facing errors.
- Do not include tokens, passwords, or raw private records in exception messages.
- Do not catch `Exception` just to keep going.
- Do not catch `BaseException` unless you are deliberately handling interpreter-exit behavior.
- Do not silently skip records without counts.
- Do not turn a failed security check into a warning.
- Do not retry or skip financial, permission, authentication, or integrity failures unless a documented policy says it is safe.
- Keep developer tracebacks separate from user-facing messages when data may be sensitive.

## 🧠 Debugging Investigation

When a failure report is confusing, investigate in layers:

1. Identify the exact boundary: input parsing, file loading, network call, configuration, calculation, or output writing.
2. Record the exception type and safe context: category, row number, file base name, setting name, or operation name.
3. Ask whether the current handler can make a real decision.
4. Remove any code from the `try` block that is not part of the risky operation.
5. Add a test that reproduces the expected failure without using private data or a live service.

This investigation prevents two common bad fixes: catching more exceptions than needed, or moving error handling so far away that the code loses the context required for a safe decision.

## ⚠️ Common Mistakes

- Catching `Exception` around a whole program and continuing.
- Handling errors far away from the code that understands them.
- Printing raw private data in error messages.
- Catching `BaseException` and accidentally trapping Ctrl+C or normal exit behavior.
- Forgetting to count skipped or rejected input.
- Using exceptions for normal decisions that simple `if` checks can handle.
- Returning from `finally` and accidentally discarding a real failure.
- Swallowing an error in `finally`.
- Turning every rejected record into a raised exception even when the caller needs a complete rejection report.
- Treating all `OSError` failures as the same next action.

## 💡 Reminder

An exception handler is a decision point. If the program cannot make a safe decision, it should not pretend it recovered.

## 🧼 Clean-Code Lens

- Keep `try` blocks small.
- Catch specific exception types.
- Put normal success work in `else` when it keeps the `try` block focused.
- Use `finally` for cleanup, not for hiding failures.
- Translate low-level exceptions only at boundaries that can add real meaning.
- Return structured results when callers need counts or reasons.
- Keep user-facing messages helpful but not revealing.
- Write one test for each important failure policy, not only the happy path.
- Prefer structured rejection data when callers need counts, reasons, or audit evidence.

## 🧪 Practice Tasks

1. Write a `parse_age(raw_age: str) -> int | None` function that rejects non-numbers and negative numbers.
2. Write a row parser that returns `None` for a missing email field.
3. Sketch a failure policy for importing 1,000 customer rows with 3 malformed rows.
4. Identify one failure that should stop a program instead of being skipped.
5. Rewrite a broad `except Exception` idea as two narrower exception handlers.
6. Extend the import-row example so the caller can count rejection reasons without printing raw records.
7. Write one `unittest` test that proves a missing required file is translated into a safe application-level message.
8. Draft a two-column table for a project you know: "safe to recover" versus "must stop."
9. Rewrite a helper that catches `OSError` broadly so it raises a domain-specific exception with `from error`.
10. Review a `finally` block and explain whether it risks hiding an exception.

## ✅ Knowledge Check

1. Why should a `try` block usually stay small?
2. What is the difference between handling an expected error and hiding a bug?
3. When is returning `None` a reasonable parsing policy?
4. Why should skipped records be counted?
5. What kind of information should not appear in user-facing error messages, and why is `except BaseException` usually a poor default in application code?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: int conversion, ValueError, minimum zero, None fallback
END

TASK 2
BEGIN
  CONSIDER: dict get, strip, contains @, parsed value or rejection marker
END

TASK 3
BEGIN
  CONSIDER: continue if safe, skipped count, report summary
END

TASK 4
BEGIN
  CONSIDER: money mismatch, missing required config, permission failure
END

TASK 5
BEGIN
  CONSIDER: ValueError, OSError, narrow handler, unexpected errors visible
END

TASK 6
BEGIN
  CONSIDER: structured result, rejection reason, row number, no raw private row
END

TASK 7
BEGIN
  CONSIDER: temporary path, FileNotFoundError, raised application error, safe file name
END

TASK 8
BEGIN
  CONSIDER: external input, recoverable category, integrity failure, stop condition
END

TASK 9
BEGIN
  CONSIDER: boundary name, low-level cause, raise from, safe message
END

TASK 10
BEGIN
  CONSIDER: cleanup only, hidden exception, Python 3.14 warning, safer restructure
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: focused risk, recovery versus concealment, invalid external input, accountability, secrets and private paths, BaseException versus Exception
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 Built-in Exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 Reference: The `try` statement](https://docs.python.org/3.14/reference/compound_stmts.html#the-try-statement)
- [Python 3.14 `sys.exit()` documentation](https://docs.python.org/3.14/library/sys.html#sys.exit)

## 🧭 Takeaways

- Exceptions report runtime problems that normal code cannot continue through.
- Good handlers are narrow, intentional, and close to the boundary.
- Strong boundaries translate low-level failures only when they can add honest meaning.
- Unknown bugs should stay visible.
- `KeyboardInterrupt` and `SystemExit` usually should not be swallowed.
- Skipped external data needs counts or reasons.
- Safe error messages help users without leaking private details.

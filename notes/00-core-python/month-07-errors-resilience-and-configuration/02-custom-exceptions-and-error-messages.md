# 02 - Custom Exceptions and Error Messages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why programs define custom exceptions.
- Create a small exception family for application boundaries.
- Translate low-level failures into application-level categories with `raise ... from ...`.
- Add safe diagnostic context without leaking secrets, private paths, or raw records.
- Test exception types, messages, chaining, and notes as part of a reliability policy.
- Decide when a built-in exception is clearer than a new custom class.

## 🧠 Layman Explanation

A custom exception is like a labeled folder for a specific kind of problem. Without labels, every failure lands in a pile called "something went wrong." With labels, the program can say, "configuration failed," "cache loading failed," "remote data failed," or "input validation failed."

The label helps the rest of the program make a better decision. A missing optional cache file might allow a fallback. A missing API token should stop startup. A malformed row in a large import might be counted and skipped. A programming bug should stay visible instead of being disguised as user input.

> Mental model: custom exceptions turn low-level trouble into a program-level signal.

The exception type is mostly for code. The message is mostly for people. Strong programs design both.

## 🌍 Why This Matters

Small scripts can survive with only built-in exceptions for a while. Larger programs need clearer failure categories because different problems require different recovery decisions.

A robust API data fetcher, for example, may need to distinguish:

- missing configuration;
- an unsafe or unsupported URL;
- a request timeout;
- malformed JSON from a remote service;
- a cache file that cannot be read;
- a stale fallback response;
- an authentication failure that must not be retried blindly.

If all of these become plain `RuntimeError`, the top-level command cannot choose a useful exit message, retry policy, fallback rule, or support note. If every tiny branch gets its own custom class, the code becomes noisy. Professional exception design sits between those extremes.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Custom exception | Your own exception class | `ConfigurationError` |
| Exception family | Related custom exceptions sharing one base class | `FetcherError` with several subclasses |
| Application boundary | Place where outside reality enters the program | Config, file, network, CLI, cache |
| Exception chaining | Preserving the original cause while raising a clearer error | `raise CacheReadError(...) from error` |
| Safe message | Helpful text that avoids private details | setting name, not secret value |
| Diagnostic note | Extra context added after catching an exception | `error.add_note("operation: cache refresh")` |
| Error taxonomy | Small set of meaningful failure categories | config, validation, remote, cache |

Most custom exceptions can be empty classes that inherit from `Exception`. The value is in the name, the boundary where the exception is raised, and the recovery policy attached to that category.

## 🧱 Designing A Small Exception Family

For a project with several boundaries, start with one application base exception. Then add subclasses only for categories the caller handles differently.

```python
class FetcherError(Exception):
    """Base class for expected robust-fetcher failures."""


class ConfigurationError(FetcherError):
    """Raised when required configuration is missing or invalid."""


class RemoteDataError(FetcherError):
    """Raised when remote data cannot be fetched or parsed safely."""


class CacheReadError(FetcherError):
    """Raised when the local cache cannot be read safely."""
```

This hierarchy lets a top-level command catch `FetcherError` for expected application failures while still letting unrelated bugs escape.

```python
def run_fetcher() -> int:
    try:
        refresh_data()
    except FetcherError as error:
        print(f"Could not refresh data: {error}")
        return 1

    return 0
```

The handler catches the application family, not every exception in the interpreter. A typo, bad attribute access, or broken function call should still produce a real traceback during development.

## ⚖️ When To Create A Custom Exception

Custom exceptions are useful when they improve decisions. They are not a decoration requirement.

| Situation | Better Choice | Reason |
|---|---|---|
| Missing required application setting | `ConfigurationError` | Caller can stop startup with a config-focused message. |
| A helper receives an impossible argument from your own code | Built-in `ValueError` or `TypeError` | The failure is a programming contract problem. |
| Local cache JSON is corrupt | `CacheReadError` chained from `json.JSONDecodeError` | Caller may fetch fresh data or report cache repair steps. |
| User typed a non-number in a prompt | Simple validation result or `ValueError` locally | The same function can ask again or show a field-level message. |
| Remote service returns malformed data | `RemoteDataError` | Caller may retry, fall back, or stop depending on policy. |
| Security check fails | Specific application error or fail-fast policy | The program must not blur an integrity/authentication failure. |

Use a custom exception when code outside the current function needs to know the failure category. Use a built-in exception when Python already communicates the programming problem clearly.

> Professional rule: add an exception class when it creates a better boundary, not when it makes the code look more advanced.

## 💻 Code Example: Safe Configuration Messages

This example validates required settings. The message names the setting, not the value. That matters when values may include tokens, customer names, private folders, or internal hostnames.

```python
class ConfigurationError(Exception):
    """Raised when required application configuration is missing or invalid."""


def require_setting(settings: dict[str, str], name: str) -> str:
    value = settings.get(name, "").strip()
    if not value:
        raise ConfigurationError(f"Missing required setting: {name}")
    return value
```

This is intentionally small. It does not need a complex object, custom fields, or logging. The lesson is the boundary: the program refuses to start without required configuration, and it avoids printing secret values.

## 🧾 Realistic Example: Chaining A JSON Cache Error

Suppose a tool reads a small JSON cache before contacting a remote service. If the JSON is corrupt, the caller should know the cache is invalid, but the original parsing detail should not disappear.

```python
import json
from pathlib import Path
from typing import Any


class CacheReadError(Exception):
    """Raised when a local cache cannot be read safely."""


def load_json_cache(path: Path) -> dict[str, Any]:
    try:
        raw_text = path.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except OSError as error:
        raise CacheReadError(f"Could not read cache file: {path.name}") from error
    except json.JSONDecodeError as error:
        raise CacheReadError(f"Cache file is not valid JSON: {path.name}") from error

    if not isinstance(data, dict):
        raise CacheReadError(f"Cache file must contain a JSON object: {path.name}")

    return data
```

The caller receives one application-level error type. The original cause is still available in the traceback for debugging because the code uses `raise ... from error`.

## 🪜 Exception Chaining Choices

Python supports a few ways to raise or re-raise exceptions. The choice affects what traceback readers see.

| Pattern | Meaning | Use When |
|---|---|---|
| `raise NewError(...) from error` | New error was directly caused by the original error | Translating low-level failure at a boundary |
| `raise` | Re-raise the active exception unchanged | Logging or cleanup before preserving the same type |
| `raise NewError(...)` inside `except` | New error happens while handling another error | The connection is implicit through context |
| `raise NewError(...) from None` | Hide the displayed direct cause | Rare user-facing simplification after preserving enough safe evidence |
| No custom exception | Built-in type is already clear | Simple local validation or programming contract failure |

For beginner professional code, prefer explicit chaining when translating a low-level exception into an application-level exception. It is easier to audit and easier to explain.

## 📝 Adding Diagnostic Notes Safely

Python exceptions have `add_note()` for attaching extra string context after an exception is caught. This is useful when one boundary has information the original function did not have.

```python
from pathlib import Path


class CacheReadError(Exception):
    """Raised when a local cache cannot be read safely."""


def load_required_cache(path: Path, operation: str) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        wrapped = CacheReadError(f"Could not read cache file: {path.name}")
        wrapped.add_note(f"operation: {operation}")
        raise wrapped from error
```

Notes appear in standard traceback rendering, so they must follow the same safety rules as messages. A note like `operation: nightly refresh` is usually safe. A note containing a full tokenized URL is not.

Use notes sparingly:

- Add operation names, row numbers, setting names, or safe category labels.
- Do not add tokens, passwords, raw payloads, or complete private records.
- Prefer structured logs or reports when the program needs machine-readable diagnostics.
- Keep the main exception message useful without requiring notes.

## 🔐 Safety And Reliability Lens

Messages should help action, not leak evidence.

Avoid:

- secret values;
- authorization headers;
- full URLs with tokens;
- raw customer rows;
- full local paths in user-facing text;
- huge payload snippets;
- internal stack details in messages shown to end users;
- vague "failed" messages that hide the next action.

Prefer:

- setting names;
- file base names;
- counts;
- operation names;
- stable error categories;
- short next-action hints;
- support-safe wording such as "check the API token setting" instead of printing the token.

Exception design also affects reliability. If an error message is safe but too vague, support cannot diagnose the issue. If it is detailed but leaks private data, the program creates a new incident while reporting the first one.

## 🧭 Message Design Checklist

Before writing an exception message, answer four questions.

| Question | Good Example | Risky Example |
|---|---|---|
| Who will see this? | CLI user, operator, test output | "Only developers" when logs are shared |
| What can they safely act on? | `Missing required setting: API_BASE_URL` | `Token abc123 failed` |
| What category failed? | `Cache file is not valid JSON` | `Something went wrong` |
| What evidence is enough? | file base name, row number, setting name | full path, raw row, request body |

Good messages are boring in the best way: clear, short, and safe to paste into a support ticket.

## 🧪 Testing Custom Exceptions

Error handling needs tests because it is easy to accidentally lose the original cause or leak sensitive text.

```python
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory


class CacheReadError(Exception):
    """Raised when a local cache cannot be read safely."""


def load_json_cache(path: Path) -> dict[str, object]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise CacheReadError(f"Cache file is not valid JSON: {path.name}") from error

    if not isinstance(data, dict):
        raise CacheReadError(f"Cache file must contain a JSON object: {path.name}")

    return data


class CacheReadErrorTests(unittest.TestCase):
    def test_invalid_json_is_translated_with_safe_message(self) -> None:
        with TemporaryDirectory() as temp_dir:
            cache_path = Path(temp_dir) / "private-cache.json"
            cache_path.write_text("{bad json", encoding="utf-8")

            with self.assertRaises(CacheReadError) as caught:
                load_json_cache(cache_path)

        message = str(caught.exception)
        self.assertIn("private-cache.json", message)
        self.assertNotIn(str(cache_path.parent), message)
        self.assertIsInstance(caught.exception.__cause__, json.JSONDecodeError)
```

The test proves three things:

- the low-level JSON error is translated into the application error;
- the message includes safe context, the file name;
- the message does not include the full private folder path.

This is a professional reliability habit. Failure behavior is not just "it raises." The type, message, cause, and privacy boundary all matter.

## 🧩 Top-Level Handling Without Hiding Bugs

Custom exceptions are most useful near a top-level boundary such as a CLI command, web route, background job, or scheduled task.

```python
class FetcherError(Exception):
    """Base class for expected fetcher failures."""


class ConfigurationError(FetcherError):
    """Raised when startup settings are invalid."""


def run(settings: dict[str, str]) -> int:
    try:
        require_setting(settings, "API_BASE_URL")
    except ConfigurationError as error:
        print(f"Configuration problem: {error}")
        return 2
    except FetcherError as error:
        print(f"Could not complete fetch: {error}")
        return 1

    return 0
```

The order matters. `ConfigurationError` is more specific than `FetcherError`, so it appears first. If the broad family handler came first, the config-specific policy would never run.

Avoid a top-level handler like this:

```python
try:
    run(settings)
except Exception:
    print("Error ignored. Continuing...")
```

That pattern can turn a broken program into a quiet data-quality problem.

## 📋 Review Rubric

Use this rubric when reviewing custom exceptions and messages.

| Level | Evidence |
|---|---|
| Needs work | Every failure becomes `Exception`, `RuntimeError`, or a broad `except Exception` handler. |
| Acceptable | Custom exceptions label real application boundaries and messages are mostly safe. |
| Professional | Exception families match recovery policy, chaining is preserved, and message privacy is tested. |
| Advanced | Error categories align with logging, exit codes, fallback rules, support workflows, and audit evidence. |

If an exception class has no caller that handles it differently and no boundary it clarifies, it may not need to exist yet.

## 🔎 Debugging Investigation

When a custom exception design feels confusing, investigate the boundary instead of adding more classes.

1. Identify the original low-level exception: `OSError`, `ValueError`, `json.JSONDecodeError`, timeout, permission failure, or something else.
2. Ask what the caller can safely do: retry, skip, stop, fall back, or report.
3. Choose the smallest application category that supports that decision.
4. Preserve the original cause with `raise ... from error` when translating.
5. Write a test that checks type, message safety, and cause.
6. Remove exception classes that no caller can explain.

This keeps the exception taxonomy practical. A good taxonomy describes recovery behavior, not the author's desire to name every possible event.

## ⚠️ Common Mistakes

- Creating dozens of custom exceptions before the program needs them.
- Raising custom exceptions for simple `if` decisions inside one function.
- Losing the original error by raising a new exception without `from error`.
- Including secret values in exception messages or notes.
- Catching a custom exception and doing nothing.
- Making error classes carry too much unrelated state.
- Catching the broad base class before specific subclasses.
- Treating authentication, permission, or integrity failures as retryable generic errors.
- Writing tests that check only "an exception happened" instead of checking type, message, and cause.

## 💡 Reminder

The exception type should tell the program what category failed. The message should tell a human what to check next. The cause should preserve what actually happened.

## 🧼 Clean-Code Lens

- Keep custom exception names specific and plain.
- Use one small exception family per application boundary when needed.
- Chain low-level failures when translating them.
- Keep messages short, actionable, and safe.
- Add notes only when they contain safe context.
- Do not use exceptions to avoid normal validation logic.
- Order `except` clauses from specific to broad.
- Test error messages for safe context, not secret values.
- Let unexpected programming bugs stay visible during development.

## 🧪 Practice Tasks

1. Create a `DataValidationError` class for a row importer and describe the caller decision it supports.
2. Write a function that raises `ConfigurationError` when `API_BASE_URL` is missing, while avoiding the value in the message.
3. Rewrite an `OSError` from reading a settings file into `ConfigurationError` with explicit chaining.
4. Add a safe diagnostic note to a translated exception using an operation name.
5. List five values that must not appear in exception messages or notes.
6. Sketch a two-level exception family for the robust API data fetcher capstone.
7. Write a `unittest` check that proves an invalid JSON cache raises `CacheReadError` and preserves `json.JSONDecodeError` as the cause.
8. Review a broad `except Exception` handler and propose narrower handlers in the correct order.

## ✅ Knowledge Check

1. Why might a program define `ConfigurationError` instead of using plain `ValueError` everywhere?
2. What does `raise NewError(...) from error` preserve?
3. Why should secret values not be included in exception messages or notes?
4. When is a built-in exception good enough?
5. Why should a specific subclass handler appear before a broad base-class handler?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: class, Exception base, row boundary, caller policy
END

TASK 2
BEGIN
  CONSIDER: lookup, strip, missing value, setting name only
END

TASK 3
BEGIN
  CONSIDER: try read, except OSError as error, raise from error
END

TASK 4
BEGIN
  CONSIDER: caught exception, add_note string, safe operation label
END

TASK 5
BEGIN
  CONSIDER: tokens, passwords, raw records, private paths, tokenized URLs
END

TASK 6
BEGIN
  CONSIDER: base FetcherError, config error, remote error, cache error
END

TASK 7
BEGIN
  CONSIDER: TemporaryDirectory, invalid JSON, assertRaises, __cause__
END

TASK 8
BEGIN
  CONSIDER: specific first, broad family later, unexpected bugs visible
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: category, original cause, credential leak, simple local validation, subclass matching order
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: User-defined Exceptions](https://docs.python.org/3.14/tutorial/errors.html#user-defined-exceptions)
- [Python 3.14 Tutorial: Exception Chaining](https://docs.python.org/3.14/tutorial/errors.html#exception-chaining)
- [Python 3.14 Tutorial: Enriching Exceptions with Notes](https://docs.python.org/3.14/tutorial/errors.html#enriching-exceptions-with-notes)
- [Python 3.14 Built-in Exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 Reference: The `raise` statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-raise-statement)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Custom exceptions label application-level failure categories.
- A small exception family is usually better than many disconnected classes.
- Exception chaining preserves the original cause for debugging.
- `add_note()` can attach useful context, but notes must follow the same privacy rules as messages.
- Safe messages mention names, categories, and next actions, not secrets or raw private data.
- Error design is part of clean architecture, testing, and support readiness.

# 04 - Logging for Real Programs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how logging differs from `print()`.
- Choose practical log levels for beginner projects.
- Add module-level loggers to Python code.
- Avoid leaking secrets or private data into logs.
- Test important log behavior with `unittest`.

## 🧠 Layman Explanation

Printing is like saying something out loud in the room. Logging is like writing a useful note in the project diary with a severity label.

`print()` is fine for tiny experiments. Logs are better when a program needs to explain what happened later, especially after it runs from a command line, scheduled task, web server, or background job.

> Mental model: logs should help future you understand what happened without exposing what should stay private.

## 🌍 Why This Matters

Real programs fail in places you are not watching: a nightly script, a user's laptop, a server, a CI job, or a background worker. Logging gives you visibility into the program's behavior.

Good logs help teams answer:

- Did the program start and finish?
- Which file or job was processed?
- Which validation rule rejected data?
- Was the failure expected, recoverable, or serious?
- What should a developer inspect next?

Bad logs create noise, leak private information, or hide useful context.

## 📚 Concept Walkthrough

| Log Level | Plain Meaning | Example Use |
|---|---|---|
| `DEBUG` | Detailed developer information | Parsed 125 rows during local debugging |
| `INFO` | Normal progress | Started log analysis |
| `WARNING` | Something unusual but recoverable | Skipped malformed line |
| `ERROR` | A requested operation failed | Could not read input file |
| `CRITICAL` | Program or system may be unusable | Required configuration is missing |

Use the lowest level that still communicates the seriousness honestly.

## 💻 Code Example

This example logs progress and rejects malformed log lines without exposing the full raw line.

```python
import logging
from dataclasses import dataclass


LOGGER = logging.getLogger("course.log_analyzer")


@dataclass(frozen=True, slots=True)
class LogEntry:
    timestamp: str
    level: str
    message: str


def parse_log_line(line: str) -> LogEntry | None:
    parts = line.strip().split(maxsplit=2)
    if len(parts) != 3:
        LOGGER.warning("skipped malformed log line with %s fields", len(parts))
        return None

    timestamp, raw_level, message = parts
    level = raw_level.upper()
    if level not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        LOGGER.warning("skipped log line with unknown level %s", level)
        return None

    return LogEntry(timestamp=timestamp, level=level, message=message)
```

The logger records what kind of problem happened, but it does not dump the whole log message. Real logs can contain names, emails, tokens, account IDs, or incident details.

## 🧰 Basic Logging Setup

Applications usually configure logging at the edge of the program, not inside every helper function.

```python
import logging


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(levelname)s:%(name)s:%(message)s",
    )
```

Library-style modules should create loggers with `logging.getLogger(__name__)` and let the application decide handlers, formats, and levels.

## 🧪 Testing Logs

Use `assertLogs()` when a log message is part of the behavior you care about.

```python
import unittest


class ParseLogLineLoggingTests(unittest.TestCase):
    def test_malformed_line_logs_warning(self) -> None:
        with self.assertLogs("course.log_analyzer", level="WARNING") as captured:
            result = parse_log_line("not-enough-fields")

        self.assertIsNone(result)
        self.assertEqual(
            captured.output,
            ["WARNING:course.log_analyzer:skipped malformed log line with 1 fields"],
        )
```

Do not assert every debug message. Test logs that protect reliability, security, or user-facing support.

## 🔐 Security And Privacy

| Risk | Bad Log | Safer Log |
|---|---|---|
| Secret token | `failed token=abc123` | `failed authentication token validation` |
| Personal data | `user alice@example.com failed` | `user lookup failed for request id 42` |
| Raw file content | Whole malformed line | Count, line number, or error category |
| Shell command | Full command with secrets | Command name and sanitized status |
| Payment data | Card or account details | Transaction reference and category |

Logs often live longer than the program run. Treat them as stored data.

## ⚠️ Common Mistakes

- Using `print()` for everything in a program that needs diagnosis later.
- Logging raw private data.
- Logging too much at `ERROR` level.
- Configuring logging in every module instead of once at the app boundary.
- Swallowing exceptions without logging useful context.
- Testing exact log text for messages that are not important behavior.
- Using f-strings in logging calls when `%s` arguments would defer formatting.

## 💡 Reminder

Log events, categories, and safe context. Do not log secrets, private records, or entire user-controlled files.

## 🧼 Clean-Code Lens

- Create one logger per module with `logging.getLogger(__name__)`.
- Configure handlers and formats in the application entry point.
- Keep log messages short and searchable.
- Use structured values as separate logging arguments.
- Include enough context to debug without exposing sensitive content.
- Write tests for warnings and errors that represent important behavior.

## 🧪 Practice Tasks

1. Add a logger to a `parse_inventory_line()` function.
2. Log a warning when a line has the wrong number of fields.
3. Log an error when the input file cannot be read, without printing the whole path if it may contain private names.
4. Write a test with `assertLogs()` for the malformed-line warning.
5. Rewrite one unsafe log message so it redacts or removes private data.

## ✅ Knowledge Check

1. How is logging different from `print()`?
2. When should a beginner use `WARNING` instead of `ERROR`?
3. Why should raw user-controlled log lines not be copied into application logs?
4. Where should logging usually be configured?
5. What does `assertLogs()` help test?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: logging import, module logger, getLogger
END

TASK 2
BEGIN
  CONSIDER: len fields, warning, safe count
END

TASK 3
BEGIN
  CONSIDER: FileNotFoundError, sanitized context, no raw private path
END

TASK 4
BEGIN
  CONSIDER: assertLogs, logger name, WARNING level
END

TASK 5
BEGIN
  CONSIDER: remove secret, request id, category
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: persistent diagnostics, recoverable unusual event, privacy, app boundary, captured log output
END
```

## 🔗 Resources

- [Python 3.14 Logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 Logging Cookbook](https://docs.python.org/3.14/howto/logging-cookbook.html)
- [Python 3.14 `unittest.assertLogs()` documentation](https://docs.python.org/3.14/library/unittest.html#unittest.TestCase.assertLogs)

## 🧭 Takeaways

- Logs are operational evidence, not random console output.
- Log levels should match seriousness.
- Safe logs avoid secrets and unnecessary private data.
- Configure logging at the program boundary.
- Important warning and error logs can be tested.


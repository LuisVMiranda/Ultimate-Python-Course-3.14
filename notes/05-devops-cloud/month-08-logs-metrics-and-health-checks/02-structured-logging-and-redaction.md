# 02 - Structured Logging And Redaction

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain structured logging in beginner-friendly language.
- Use Python's `logging` module with JSON-friendly event fields.
- Redact sensitive values before they reach log output.
- Test that log records contain useful context without leaking secrets.

## 🧠 Layman Explanation

A plain log line says, "something happened." A structured log line says, "something happened, and here are the labeled details." Labels matter because computers can search, filter, count, and alert on them.

If a service writes `checkout failed`, a teammate still has to ask which request, which operation, and whether the failure was expected. If the service writes a structured event with `service`, `operation`, `request_id`, `status`, and `reason`, the support path is shorter.

> Mental model: structured logs are receipts for service behavior, but receipts should never print secret numbers.

## 🌍 Why This Matters

In real operations work, logs are often collected into searchable tools. Even when you are using only local files, structured logs prepare you for that professional workflow.

| Field | Why It Helps | Safety Concern |
|---|---|---|
| `timestamp` | Sorts events by time | Avoid local-only ambiguity when sharing |
| `level` | Shows severity | Do not mark everything as `ERROR` |
| `request_id` | Connects related events | Use opaque IDs, not private data |
| `operation` | Shows what code path ran | Keep names stable |
| `duration_ms` | Supports latency review | Avoid misleading units |
| `fields` | Adds context | Redact sensitive keys |

Python's standard `logging` module gives you loggers, levels, handlers, filters, and formatters. This lesson keeps the mechanics small while teaching a professional pattern.

## 📚 Concept Walkthrough

Structured logging has three main steps:

1. Build the event as a dictionary.
2. Redact sensitive fields.
3. Send the serialized event through a logger.

The logger should describe the event. The event fields should carry the details. Avoid putting secret values into the message string, because redaction is harder after a sentence has already been assembled.

## 💻 Code Example

This example writes JSON log events into an in-memory stream so the test can inspect the output.

```python
from io import StringIO
import json
import logging
import unittest


SENSITIVE_KEYS = {"password", "token", "api_key", "authorization", "secret"}


def redact_value(key: str, value: object) -> object:
    if key.lower() in SENSITIVE_KEYS:
        return "***REDACTED***"
    return value


def build_log_event(
    service: str,
    operation: str,
    level: str,
    message: str,
    fields: dict[str, object],
) -> dict[str, object]:
    clean_fields = {key: redact_value(key, value) for key, value in fields.items()}
    return {
        "service": service,
        "operation": operation,
        "level": level,
        "message": message,
        "fields": clean_fields,
    }


def configure_stream_logger(stream: StringIO) -> logging.Logger:
    logger = logging.getLogger("course.devops.structured")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_event(logger: logging.Logger, event: dict[str, object]) -> None:
    level_name = str(event["level"]).upper()
    level = logging.getLevelNamesMapping().get(level_name, logging.INFO)
    logger.log(level, json.dumps(event, sort_keys=True))


class StructuredLoggingTests(unittest.TestCase):
    def test_log_event_is_json_and_redacted(self) -> None:
        stream = StringIO()
        logger = configure_stream_logger(stream)
        event = build_log_event(
            service="billing-worker",
            operation="send_invoice",
            level="INFO",
            message="invoice queued",
            fields={"request_id": "req-778", "api_key": "private-key"},
        )
        log_event(logger, event)
        written = json.loads(stream.getvalue())
        self.assertEqual(written["fields"]["api_key"], "***REDACTED***")
        self.assertEqual(written["fields"]["request_id"], "req-778")

    def test_unknown_level_falls_back_to_info(self) -> None:
        stream = StringIO()
        logger = configure_stream_logger(stream)
        event = build_log_event("orders-api", "create", "NOTICE", "queued", {})
        log_event(logger, event)
        self.assertIn('"level": "NOTICE"', stream.getvalue())


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Logging raw tokens, passwords, session cookies, or authorization headers.
- Building one giant message string instead of structured fields.
- Reconfiguring the root logger from inside a reusable library.
- Using inconsistent field names across services.
- Forgetting to test that redaction actually happens.

## 💡 Reminder

Redaction must happen before the event leaves your code. Do not assume a later tool will clean the log safely.

## 🧼 Clean-Code Lens

- Keep redaction in one small function.
- Pass context as fields instead of hiding it inside text.
- Configure handlers at the application edge.
- Use stable logger names.
- Test emitted logs with a stream or fake handler before trusting them.

## 🧪 Practice Tasks

1. Add `session_cookie` to `SENSITIVE_KEYS`.
2. Add a `duration_ms` field and log a slow request.
3. Write a test that proves `password` is redacted.
4. Explain why a library should usually avoid calling `logging.basicConfig()`.
5. Add a `status` field with values such as `ok`, `failed`, or `retrying`.

## ✅ Knowledge Check

1. What makes a log structured?
2. Why should redaction happen before the event is serialized?
3. Which function maps unknown log levels to a safe default?
4. Why does the example set `logger.propagate = False`?
5. What kind of value should never appear in a log file?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: dictionary fields, JSON, stable names
  WATCH: redact before output, no later cleanup assumption
  CONSIDER: log_event, getLevelNamesMapping, INFO fallback
  WATCH: avoid duplicate root output in tests
  CONSIDER: tokens, passwords, cookies, authorization headers
END
```

## 🔗 Resources

- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Structured logs make operational evidence searchable and testable.
- Redaction is part of logging design, not an optional cleanup step.
- Python's `logging` module is flexible enough for professional patterns when configured deliberately.

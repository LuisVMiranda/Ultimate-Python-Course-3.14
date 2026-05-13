# Structured Logs, Redaction, and Run Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why structured log lines are easier to search than loose sentences.
- Write JSON Lines style log records with safe fields.
- Redact private-looking values before they reach logs or reports.
- Separate operational logs from learner-facing Markdown run reports.

## 🧠 Layman Explanation

A plain log line is like a paragraph in a notebook. A structured log line is like a row in a spreadsheet. Humans can still read it, but tools can filter by fields such as `job`, `status`, or `review_count`.

> Key mental model: structured logs make automation searchable after the run is over.

## 🌍 Why This Matters

Team scripts often produce two kinds of evidence. Logs help maintainers troubleshoot. Reports help stakeholders decide what to do next. Logs can be more technical, but they still need privacy rules. Reports should usually contain summaries, counts, and review instructions instead of raw private records.

| Evidence Type | Audience | Good Contents | Risky Contents |
|---|---|---|---|
| Structured log | Developer or operator | job, status, duration, count | token, full path, raw email |
| Markdown report | Reviewer or manager | missing count, stale count, output name | source file contents |
| JSON manifest | Future rerun | fingerprints, relative names, timestamps | personal notes |

## 📚 Concept Walkthrough

JSON Lines means one JSON object per line. Python's `logging` module does not require JSON, but you can create a small formatter that turns selected record attributes into JSON. The important habit is to control which fields are allowed through.

Redaction means replacing sensitive text with a safe marker, such as `[REDACTED_EMAIL]`. It is not perfect security, but it prevents casual leaks in common reports.

## 💻 Code Example

```python
import io
import json
import logging
import re


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w.-]+")


def redact_text(value: str) -> str:
    return EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)


class JsonLineFormatter(logging.Formatter):
    allowed_fields = {"job", "status", "review_count", "output_name"}

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": redact_text(record.getMessage()),
        }
        for field in self.allowed_fields:
            if hasattr(record, field):
                raw_value = getattr(record, field)
                payload[field] = redact_text(str(raw_value))
        return json.dumps(payload, sort_keys=True)


def build_logger(stream: io.StringIO) -> logging.Logger:
    logger = logging.getLogger("backup_check.lesson02")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonLineFormatter())
    logger.addHandler(handler)
    logger.propagate = False
    return logger


stream = io.StringIO()
logger = build_logger(stream)
logger.warning(
    "review needed for owner alice@example.test",
    extra={
        "job": "backup-check",
        "status": "review",
        "review_count": 3,
        "output_name": "2026-05-04-backup-report.md",
    },
)

line = stream.getvalue().strip()
print(json.loads(line)["message"])
print(json.loads(line)["review_count"])
```

The formatter ignores random extra fields and only publishes fields from `allowed_fields`. This is a simple allowlist. Real production systems may need stronger redaction, access control, and log retention rules.

## ⚠️ Common Mistakes

- Dumping an entire data row into a log because it is convenient during debugging.
- Redacting only reports while leaving sensitive values in logs.
- Letting every caller invent its own field names.
- Treating JSON logs as a replacement for human-readable reports.
- Forgetting that logs can be copied into tickets, chat, or monitoring tools.

## 💡 Reminder

Allowlist what may be logged. Do not try to remember every possible thing that should be blocked.

## 🧼 Clean-Code Lens

- Put redaction in one small function that tests can exercise.
- Keep log payload keys stable across runs.
- Store output filenames instead of absolute output paths.
- Use counts and review categories instead of raw records.
- Make report text clear enough that a non-programmer can act on it.

## 🧪 Practice Tasks

1. Add redaction for values that look like `token=abc123`.
2. Add a `duration_ms` allowed field.
3. Explain why `source_path` should usually be a relative name, not an absolute path.
4. Create a Markdown report summary from the same `review_count`.
5. Write a test idea for the redaction function.

## ✅ Knowledge Check

1. What makes a structured log easier to search?
2. Why is an allowlist safer than logging every attribute on a record?
3. What is the difference between a log and a stakeholder report?
4. Why should redaction happen before output is written?
5. Which values are safe candidates for backup-check logs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: stable fields, allowlist, audience, before persistence, counts/status/output names
  WATCH: JSON formatting does not automatically make data safe
END

PRACTICE
BEGIN
  CONSIDER: regex, allowed_fields, relative paths, Markdown summary, redaction cases
  WATCH: do not log raw tokens while testing token redaction
END
```

## 🔗 Resources

- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `re` documentation](https://docs.python.org/3.14/library/re.html)

## 🧭 Takeaways

- Structured logs use stable fields that tools can filter.
- Redaction belongs in both logs and generated reports.
- Allowlisted fields reduce accidental data exposure.

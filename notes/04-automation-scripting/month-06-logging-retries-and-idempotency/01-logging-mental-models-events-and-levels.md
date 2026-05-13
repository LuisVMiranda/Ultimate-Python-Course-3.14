# Logging Mental Models, Events, and Levels

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain logging as a timeline of important automation events.
- Choose `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` levels for script behavior.
- Configure a named logger without relying on scattered `print()` calls.
- Record useful events without exposing private local paths or secrets.

## 🧠 Layman Explanation

A log is the script's work diary. It says what the script tried, what happened, and what a future maintainer should inspect. A `print()` message is usually for the person watching the terminal right now. A log message is for the person who needs to understand the run later.

> Key mental model: logs are evidence, not decoration.

## 🌍 Why This Matters

Operations scripts often run overnight, on another machine, or inside a scheduler with no one watching. When a backup check fails or an API sync skips records, the log may be the only clue. Professional automation needs logs that are clear enough for troubleshooting and careful enough not to leak private data.

| Level | Everyday Meaning | Automation Example |
|---|---|---|
| `DEBUG` | Details for developers | "scanned 42 candidate files" |
| `INFO` | Normal important progress | "backup report written" |
| `WARNING` | Something needs review | "3 files missing from backup" |
| `ERROR` | A run step failed | "manifest could not be read" |
| `CRITICAL` | The tool cannot continue safely | "backup destination is outside approved workspace" |

## 📚 Concept Walkthrough

Python's `logging` module uses named loggers. The common professional pattern is `logging.getLogger(__name__)`, because the logger name follows the module name. A logger emits records. A handler sends those records somewhere, such as the terminal or a file. A formatter decides how the record looks.

This lesson keeps configuration small: one stream handler, one formatter, and no duplicate handlers if the configuration function is called twice.

## 💻 Code Example

```python
import io
import logging
from dataclasses import dataclass


@dataclass(frozen=True)
class BackupEvent:
    job_name: str
    status: str
    scanned_files: int
    review_items: int


def configure_logger(stream: io.StringIO) -> logging.Logger:
    logger = logging.getLogger("backup_check.lesson01")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_backup_event(logger: logging.Logger, event: BackupEvent) -> None:
    if event.review_items:
        logger.warning(
            "%s finished with %s review items after scanning %s files",
            event.job_name,
            event.review_items,
            event.scanned_files,
        )
    else:
        logger.info("%s finished successfully after scanning %s files", event.job_name, event.scanned_files)


stream = io.StringIO()
lesson_logger = configure_logger(stream)
log_backup_event(lesson_logger, BackupEvent("daily-backup-check", "review", 12, 2))

print(stream.getvalue().strip())
```

This code logs counts and a job name, not full file paths or user names. A future operations report can link this run to a manifest without exposing the machine's private folder layout.

## ⚠️ Common Mistakes

- Using `print()` for every diagnostic message and then losing the output after the terminal closes.
- Logging secrets, tokens, full home-directory paths, or raw customer data.
- Treating every problem as `ERROR`, which makes normal review items look like outages.
- Calling `basicConfig()` in reusable library code and surprising the application that imports it.
- Adding handlers repeatedly until every log line appears multiple times.

## 💡 Reminder

Choose the log level by what the next human should do, not by how dramatic the message feels.

## 🧼 Clean-Code Lens

- Configure logging near the application entry point.
- Use module-level loggers in reusable modules.
- Log stable facts: counts, statuses, run IDs, output names, and review reasons.
- Keep private values out of messages unless there is a reviewed redaction policy.
- Avoid formatting log strings with f-strings when arguments can be deferred by the logger.

## 🧪 Practice Tasks

1. Change the sample event so it logs an `INFO` line instead of a `WARNING` line.
2. Add a `duration_seconds` field and include it in the message.
3. Write down three values that should not appear in a backup log.
4. Add a second event and confirm the logger does not duplicate handlers.
5. Explain which level you would use for "backup folder not found" and why.

## ✅ Knowledge Check

1. Why is a log different from a `print()` message?
2. What does `logging.getLogger(__name__)` help organize?
3. Why should scripts avoid logging full local paths by default?
4. Which level fits a run that completes but has missing backup files?
5. Why can repeated handler setup create confusing output?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: durable evidence, named logger hierarchy, privacy, WARNING, duplicate handlers
  WATCH: normal review item is not always a crash
END

PRACTICE
BEGIN
  CONSIDER: review_items equals zero, duration, private path, token, username
  WATCH: configure once or clear/guard handlers
END
```

## 🔗 Resources

- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 Logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Official Python 3.14 `io` documentation](https://docs.python.org/3.14/library/io.html)

## 🧭 Takeaways

- Logging gives automation a reviewable timeline.
- Log levels should reflect operational meaning.
- Useful logs describe what happened without leaking sensitive details.

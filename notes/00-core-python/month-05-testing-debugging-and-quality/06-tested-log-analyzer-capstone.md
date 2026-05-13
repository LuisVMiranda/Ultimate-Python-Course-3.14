# 06 - Tested Log Analyzer Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small tested log analysis project.
- Parse realistic log lines into structured records.
- Summarize severity counts and suspicious patterns.
- Keep file I/O separate from parsing and reporting logic.
- Define tests, logs, and quality gates for a portfolio-ready capstone.

## 🧠 Layman Explanation

A log analyzer is like a careful reader for a system diary. It does not fix the system by itself. It reads entries, groups them, and points out what deserves attention.

This capstone reads a text file of log entries, counts messages by severity, notices repeated warnings and errors, and produces a short report. The professional part is not the size of the program. The professional part is that the behavior is tested, the boundaries are safe, and the design can grow.

> Mental model: a useful analyzer turns messy operational text into trustworthy signals.

## 🌍 Why This Matters

Log analysis appears in backend development, DevOps, cybersecurity, QA, data operations, and support engineering. Even junior developers may need to inspect application logs, failed jobs, import errors, or customer support traces.

This project demonstrates job-ready habits:

- Parse external text carefully.
- Preserve valid data while handling malformed lines.
- Separate pure logic from file access.
- Write tests for normal, edge, and failure paths.
- Log analyzer progress without exposing sensitive log content.
- Explain quality gates in a README.

## 📚 Project Scope

| Area | Required | Not Required Yet |
|---|---|---|
| Input | UTF-8 text file with one log entry per line | Live log streaming |
| Parsing | Timestamp, level, and message | Full timestamp validation library |
| Summary | Counts by level and skipped-line count | Dashboards |
| Signals | Repeated warning/error messages | Machine learning anomaly detection |
| Output | Plain-text report string | HTML or PDF report |
| Tests | Parser, summary, report, and file boundary tests | Full CI pipeline |
| Logging | Safe progress and warning events | Centralized log platform |

## 🗂️ Suggested Project Layout

```text
log_analyzer/
  analyzer.py
  reports.py
  storage.py
  app.py
  test_analyzer.py
  test_reports.py
  test_storage.py
  samples/
    app.log
  README.md
```

Keep the first version small enough to finish and explain.

## 💻 Code Example: Core Data Model

```python
from dataclasses import dataclass


VALID_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}


@dataclass(frozen=True, slots=True)
class LogEntry:
    timestamp: str
    level: str
    message: str


@dataclass(frozen=True, slots=True)
class LogSummary:
    counts_by_level: dict[str, int]
    skipped_lines: int
    repeated_alerts: list[str]
```

These dataclasses keep records explicit. `slots=True` keeps the shape small and predictable for this beginner project.

## 🧩 Parser

```python
def parse_log_line(line: str) -> LogEntry | None:
    parts = line.strip().split(maxsplit=2)
    if len(parts) != 3:
        return None

    timestamp, raw_level, message = parts
    level = raw_level.upper()
    if level not in VALID_LEVELS:
        return None
    if not message.strip():
        return None

    return LogEntry(timestamp=timestamp, level=level, message=message.strip())
```

The parser returns `None` for malformed lines so the analyzer can count skipped input. A stricter version could raise a custom exception, but this beginner version keeps batch processing simple.

## 📊 Analyzer

```python
def summarize_entries(lines: list[str]) -> LogSummary:
    counts_by_level = {level: 0 for level in sorted(VALID_LEVELS)}
    skipped_lines = 0
    alert_messages: dict[str, int] = {}

    for line in lines:
        entry = parse_log_line(line)
        if entry is None:
            skipped_lines += 1
            continue

        counts_by_level[entry.level] += 1
        if entry.level in {"WARNING", "ERROR", "CRITICAL"}:
            alert_messages[entry.message] = alert_messages.get(entry.message, 0) + 1

    repeated_alerts = sorted(
        message
        for message, count in alert_messages.items()
        if count >= 2
    )
    return LogSummary(
        counts_by_level=counts_by_level,
        skipped_lines=skipped_lines,
        repeated_alerts=repeated_alerts,
    )
```

This function is pure: it receives lines and returns a summary. That makes it easy to test.

## 🧾 Report Builder

```python
def build_report(summary: LogSummary) -> str:
    lines = ["Log Analysis Report", "==================="]

    for level, count in summary.counts_by_level.items():
        lines.append(f"{level}: {count}")

    lines.append(f"Skipped lines: {summary.skipped_lines}")
    if summary.repeated_alerts:
        lines.append("Repeated alerts:")
        for message in summary.repeated_alerts:
            lines.append(f"- {message}")
    else:
        lines.append("Repeated alerts: none")

    return "\n".join(lines)
```

Report formatting is separate from parsing so tests can check it directly. Because repeated alerts may include message text from the input log, treat generated reports as private unless the source log is sanitized sample data. A later production version could redact messages or group them by safe categories.

## 🧪 Minimum Tests

```python
import unittest


class ParseLogLineTests(unittest.TestCase):
    def test_parses_valid_error_line(self) -> None:
        entry = parse_log_line("2026-05-01T09:15:00Z ERROR payment timeout")

        self.assertIsNotNone(entry)
        assert entry is not None
        self.assertEqual(entry.level, "ERROR")
        self.assertEqual(entry.message, "payment timeout")

    def test_unknown_level_is_skipped(self) -> None:
        self.assertIsNone(parse_log_line("2026-05-01T09:15:00Z TRACE hello"))


class SummarizeEntriesTests(unittest.TestCase):
    def test_counts_levels_and_skipped_lines(self) -> None:
        summary = summarize_entries([
            "2026-05-01T09:15:00Z INFO started",
            "2026-05-01T09:16:00Z ERROR payment timeout",
            "not a valid line",
        ])

        self.assertEqual(summary.counts_by_level["INFO"], 1)
        self.assertEqual(summary.counts_by_level["ERROR"], 1)
        self.assertEqual(summary.skipped_lines, 1)

    def test_repeated_alerts_are_reported_once(self) -> None:
        summary = summarize_entries([
            "2026-05-01T09:16:00Z ERROR payment timeout",
            "2026-05-01T09:17:00Z WARNING cache slow",
            "2026-05-01T09:18:00Z ERROR payment timeout",
        ])

        self.assertEqual(summary.repeated_alerts, ["payment timeout"])
```

Add more tests for report headings, empty input, lowercase levels, and file-loading boundaries.

## 🧱 File Boundary

Keep file reading tiny and explicit.

```python
from pathlib import Path


def read_log_lines(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(f"Log file not found: {path.name}")
    return path.read_text(encoding="utf-8").splitlines()
```

Notice that the error uses `path.name` instead of the full path. Full paths can reveal usernames, customer names, or private folder structures.

## 🔐 Security, Privacy, And Correctness Requirements

| Requirement | Reason |
|---|---|
| Treat log files as untrusted input | Logs may be malformed or user-controlled |
| Avoid logging raw private log lines | Logs can contain secrets or personal data |
| Treat generated reports as sensitive | Reports may repeat private log message text |
| Use UTF-8 explicitly | Avoid platform-dependent surprises |
| Keep parsing pure | Easier tests and safer refactors |
| Count skipped lines | Bad data should be visible |
| Reject unknown levels | Prevent misleading summaries |
| Avoid shell commands | File reading does not need a shell |
| Use sample logs only | Do not commit private operational logs |

## 🪜 Build Plan

| Step | Build | Prove It Works |
|---|---|---|
| 1 | `LogEntry` and `LogSummary` dataclasses | Simple construction test or parser test |
| 2 | `parse_log_line()` | Valid, malformed, unknown-level tests |
| 3 | `summarize_entries()` | Counts, skipped lines, repeated alerts |
| 4 | `build_report()` | Heading, counts, repeated-alert output |
| 5 | `read_log_lines()` | Temporary-file and missing-file tests |
| 6 | `app.py` coordinator | Manual sample run |
| 7 | README and quality gates | Explain run, test, coverage, privacy |

## ⚠️ Common Mistakes

- Letting file reading, parsing, counting, and printing live in one function.
- Crashing the whole analyzer on one malformed line without a policy.
- Logging full raw log entries.
- Forgetting tests for empty input and unknown levels.
- Counting repeated informational messages as alerts.
- Treating coverage as more important than meaningful checks.
- Committing real company or customer logs as samples.

## 💡 Reminder

A capstone is portfolio evidence. Make it small, tested, explainable, and safe with realistic sample data.

## 🧼 Clean-Code Lens

- Keep parsing, analysis, reporting, and storage separate.
- Use dataclasses for records that move between functions.
- Return values instead of printing inside core logic.
- Make invalid-data behavior explicit.
- Test one behavior per test method.
- Document privacy limits in the README.

## 🧪 Practice Tasks

1. Create the suggested project files.
2. Implement `parse_log_line()` and tests for valid, malformed, and unknown-level input.
3. Implement `summarize_entries()` and tests for counts, skipped lines, and repeated alerts.
4. Implement `build_report()` and test the report heading plus at least one count line.
5. Implement `read_log_lines()` with a missing-file test.
6. Add a README section listing the capstone quality gates.

## ✅ Knowledge Check

1. Why should the parser return structured data instead of printing immediately?
2. Why should malformed lines be counted?
3. What makes raw logs privacy-sensitive?
4. Which function should be easiest to test: `summarize_entries()` or the CLI coordinator? Why?
5. What belongs in the capstone README's quality section?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: analyzer, reports, storage, app, tests, samples, README
END

TASK 2
BEGIN
  CONSIDER: split max fields, valid levels, None for malformed
END

TASK 3
BEGIN
  CONSIDER: counts dict, skipped counter, repeated warning/error messages
END

TASK 4
BEGIN
  CONSIDER: report title, level lines, skipped line, repeated alerts
END

TASK 5
BEGIN
  CONSIDER: Path, is_file, read_text utf-8, FileNotFoundError
END

TASK 6
BEGIN
  CONSIDER: test command, coverage command, privacy note, sample data only
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: reusable data, visibility, secrets and personal data, pure function, run/test/coverage/privacy gates
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 Logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Coverage.py documentation](https://coverage.readthedocs.io/en/latest/)

## 🧭 Takeaways

- Log analysis turns operational text into signals.
- External log files must be treated as untrusted and privacy-sensitive.
- Pure parsing, summarizing, and reporting functions are easier to test.
- Safe logging avoids copying raw private log content.
- A strong beginner capstone includes tests, coverage review, documentation, and clear boundaries.

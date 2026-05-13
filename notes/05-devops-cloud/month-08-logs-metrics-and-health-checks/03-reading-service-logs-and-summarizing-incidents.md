# 03 - Reading Service Logs And Summarizing Incidents

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read JSON Lines service logs from a local file.
- Skip malformed records without crashing the whole report.
- Summarize errors and slow operations.
- Produce a compact incident-support summary.

## 🧠 Layman Explanation

During an incident, a log file can feel like a noisy room. Your job is not to read every line forever. Your job is to pull out the facts that help the team decide what to do next.

JSON Lines is a practical format for logs because each line is one JSON object. If one line is broken, the parser can report that line and continue with the rest.

> Mental model: an incident summary should be a short map through noisy evidence, not another pile of noise.

## 🌍 Why This Matters

Junior DevOps work often includes first-pass triage: collect logs, identify repeated failures, list slow operations, and hand the evidence to the right owner. This does not require production access in a lesson. You can learn the workflow with local fixtures.

| Summary Item | Why It Helps | Example |
|---|---|---|
| Total events | Shows data volume | `240 events scanned` |
| Error count | Shows failure level | `12 ERROR events` |
| Top operations | Shows hot paths | `checkout: 9 errors` |
| Slow events | Shows latency clues | `duration_ms >= 500` |
| Malformed lines | Shows evidence quality | `line 8 was not JSON` |

The summary should not include raw secrets, full customer records, or private payloads.

## 📚 Concept Walkthrough

A simple log summarizer needs boundaries:

1. Read only the file path given by the operator.
2. Parse one line at a time.
3. Validate required fields.
4. Count useful categories.
5. Preserve parse errors as evidence.
6. Write a short report.

This pattern is safer than loading a huge file into memory and hoping every line is valid.

## 💻 Code Example

This example creates a small JSON Lines fixture, reads it, and summarizes error and latency signals.

```python
from dataclasses import dataclass
from pathlib import Path
import json
import shutil
import unittest


@dataclass(frozen=True)
class ParsedLog:
    level: str
    operation: str
    duration_ms: int
    message: str


@dataclass(frozen=True)
class LogSummary:
    total_events: int
    error_events: int
    slow_events: int
    malformed_lines: tuple[int, ...]
    errors_by_operation: dict[str, int]


def reset_folder(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def parse_log_line(line: str) -> ParsedLog:
    payload = json.loads(line)
    return ParsedLog(
        level=str(payload["level"]).upper(),
        operation=str(payload["operation"]),
        duration_ms=int(payload.get("duration_ms", 0)),
        message=str(payload.get("message", "")),
    )


def summarize_log_file(path: Path, slow_threshold_ms: int = 500) -> LogSummary:
    total = 0
    errors = 0
    slow = 0
    malformed: list[int] = []
    by_operation: dict[str, int] = {}
    with path.open("r", encoding="utf-8") as log_file:
        for line_number, line in enumerate(log_file, start=1):
            if not line.strip():
                continue
            try:
                event = parse_log_line(line)
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                malformed.append(line_number)
                continue
            total += 1
            if event.level in {"ERROR", "CRITICAL"}:
                errors += 1
                by_operation[event.operation] = by_operation.get(event.operation, 0) + 1
            if event.duration_ms >= slow_threshold_ms:
                slow += 1
    return LogSummary(total, errors, slow, tuple(malformed), dict(sorted(by_operation.items())))


def format_incident_summary(summary: LogSummary) -> str:
    lines = [
        f"events scanned: {summary.total_events}",
        f"error events: {summary.error_events}",
        f"slow events: {summary.slow_events}",
        f"malformed lines: {list(summary.malformed_lines)}",
    ]
    for operation, count in summary.errors_by_operation.items():
        lines.append(f"errors for {operation}: {count}")
    return "\n".join(lines)


class ServiceLogSummaryTests(unittest.TestCase):
    def test_summarizer_counts_errors_slow_events_and_bad_lines(self) -> None:
        root = Path(".verification-temp") / "service-log-summary"
        reset_folder(root)
        log_path = root / "service.jsonl"
        rows = [
            {"level": "INFO", "operation": "checkout", "duration_ms": 120, "message": "ok"},
            {"level": "ERROR", "operation": "checkout", "duration_ms": 650, "message": "gateway timeout"},
            "not json",
            {"level": "CRITICAL", "operation": "billing", "duration_ms": 900, "message": "dependency down"},
        ]
        with log_path.open("w", encoding="utf-8") as log_file:
            for row in rows:
                if isinstance(row, str):
                    log_file.write(row + "\n")
                else:
                    log_file.write(json.dumps(row) + "\n")
        summary = summarize_log_file(log_path)
        self.assertEqual(summary.total_events, 3)
        self.assertEqual(summary.error_events, 2)
        self.assertEqual(summary.slow_events, 2)
        self.assertEqual(summary.malformed_lines, (3,))
        self.assertIn("errors for checkout: 1", format_incident_summary(summary))


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Crashing the whole summarizer because one log line is malformed.
- Reading huge files into memory instead of streaming line by line.
- Reporting raw sensitive fields in an incident handoff.
- Ignoring malformed lines and pretending the evidence is complete.
- Treating slow events and failed events as the same problem.

## 💡 Reminder

Incident summaries should preserve uncertainty. If some lines failed to parse, say so directly.

## 🧼 Clean-Code Lens

- Use a data class for parsed records.
- Keep parsing separate from summarizing.
- Catch only the errors you expect from malformed evidence.
- Sort output for stable review.
- Keep thresholds explicit and named.

## 🧪 Practice Tasks

1. Add a `warning_events` count.
2. Add a maximum line count argument to stop after a bounded scan.
3. Include the three slowest operations in the summary.
4. Write a test for a line missing the `operation` field.
5. Explain why malformed-line numbers are useful evidence.

## ✅ Knowledge Check

1. Why is JSON Lines useful for service logs?
2. Which function separates parsing one row from summarizing the file?
3. Why should malformed lines be reported instead of silently ignored?
4. What does `slow_threshold_ms` control?
5. Why is streaming line by line safer for large logs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: one JSON object per line, partial failure
  WATCH: parse_log_line versus summarize_log_file
  CONSIDER: evidence quality, uncertainty, line numbers
  WATCH: latency threshold, slow event count
  CONSIDER: bounded memory, large files, operational safety
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [JSON Lines format documentation](https://jsonlines.org/)

## 🧭 Takeaways

- A log summarizer turns event noise into operational evidence.
- Good parsers report malformed records without losing the rest of the file.
- Incident handoffs should be compact, honest, and safe to share.

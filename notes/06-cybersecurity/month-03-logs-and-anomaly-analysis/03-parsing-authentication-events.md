# 03 - Parsing Authentication Events

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Parse simple authentication log lines into structured Python objects.
- Validate timestamps, usernames, IP addresses, event names, and reasons.
- Preserve malformed lines as reviewable parse errors.
- Avoid brittle parsing that silently accepts bad evidence.
- Write tests for valid and invalid log examples.

## 🧠 Layman Explanation

Parsing is like turning messy notes into a clean spreadsheet. A person can read a sentence and guess what it means, but a program needs clear columns. If a line does not fit the expected shape, the program should say so instead of pretending.

> Mental model: parsing turns text into structured facts, and validation tells you which facts are trustworthy enough to summarize.

## 🌍 Why This Matters

Authentication systems produce logs in many formats. A defensive beginner project should start with one documented training format and reject surprises. That is more professional than writing a loose parser that accepts almost anything.

This lesson uses a training format like:

```text
2026-05-05T08:00:00+00:00 event=login_failed user=ana source=203.0.113.10 reason=bad_password
```

In real jobs, you would adapt the parser to the system's documented log format and test it against approved samples.

## 📚 Concept Walkthrough

| Field | Example | Validation Habit |
|---|---|---|
| Timestamp | `2026-05-05T08:00:00+00:00` | Parse as an aware datetime |
| Event | `login_failed` | Accept known event names only |
| User | `ana` | Keep a conservative username pattern |
| Source | `203.0.113.10` | Validate as an IP address |
| Reason | `bad_password` | Accept known reason words only |

Structured parsing helps later lessons count failures, compare time windows, and explain why a line was ignored.

## 💻 Code Example

```python
from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from datetime import datetime


LINE_PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"event=(?P<event>login_success|login_failed)\s+"
    r"user=(?P<user>[A-Za-z0-9_.@-]{1,80})\s+"
    r"source=(?P<source>[0-9A-Fa-f:.]{3,45})\s+"
    r"reason=(?P<reason>[a-z_]{1,40})$"
)


@dataclass(frozen=True)
class AuthEvent:
    timestamp: datetime
    event: str
    user: str
    source: str
    reason: str


@dataclass(frozen=True)
class ParseIssue:
    line_number: int
    message: str
    raw_preview: str


def parse_auth_line(line: str) -> AuthEvent:
    match = LINE_PATTERN.fullmatch(line.strip())
    if match is None:
        raise ValueError("line does not match the approved authentication format")

    timestamp = datetime.fromisoformat(match.group("timestamp"))
    if timestamp.tzinfo is None:
        raise ValueError("timestamp must include a timezone offset")

    source = str(ipaddress.ip_address(match.group("source")))
    return AuthEvent(
        timestamp=timestamp,
        event=match.group("event"),
        user=match.group("user"),
        source=source,
        reason=match.group("reason"),
    )


def parse_auth_lines(lines: list[str]) -> tuple[list[AuthEvent], list[ParseIssue]]:
    events: list[AuthEvent] = []
    issues: list[ParseIssue] = []
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            events.append(parse_auth_line(line))
        except ValueError as exc:
            issues.append(ParseIssue(line_number, str(exc), line[:80]))
    return events, issues


sample_lines = [
    "2026-05-05T08:00:00+00:00 event=login_failed user=ana source=203.0.113.10 reason=bad_password",
    "not a useful authentication log line",
]

parsed, parse_issues = parse_auth_lines(sample_lines)
print(parsed)
print(parse_issues)
```

The parser keeps valid events and malformed-line issues separate. That lets a report say, "12 events parsed and 2 lines need review" instead of silently dropping evidence.

## ⚠️ Common Mistakes

- Splitting on spaces and assuming every token is present.
- Accepting timestamps without time zones.
- Treating invalid IP addresses as normal strings.
- Dropping malformed lines without recording a count.
- Expanding the parser to every possible log format before testing one format well.

## 💡 Reminder

A strict parser is easier to trust than a flexible parser that guesses.

## 🧼 Clean-Code Lens

- Store parsed events in a dataclass.
- Raise clear `ValueError` messages for invalid lines.
- Keep raw previews short to avoid leaking whole log lines.
- Validate fields before using them in anomaly rules.
- Return parse issues as data, not only printed warnings.

## 🧪 Practice Tasks

1. Add an allowed `account_locked` event and update the parser.
2. Write a malformed line with a missing `reason=` token and predict the issue.
3. Add a test for a timestamp without a timezone offset.
4. Explain why storing only an 80-character raw preview is safer than storing the whole line.

## ✅ Knowledge Check

1. Why does this parser use `fullmatch()` instead of `search()`?
2. What can go wrong if timestamps have no timezone?
3. Why should invalid IP addresses be rejected?
4. What is the purpose of `ParseIssue`?
5. Why is one documented training format better than an untested universal parser?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: whole-line validation, avoid partial acceptance
END

CHECK 2
BEGIN
  CONSIDER: ordering, time windows, cross-system comparison
END

CHECK 3
BEGIN
  CONSIDER: evidence quality, grouping, false summaries
END

CHECK 4
BEGIN
  CONSIDER: malformed evidence, review count, privacy preview
END

CHECK 5
BEGIN
  CONSIDER: testability, clarity, known contract
END
```

## 🔗 Resources

- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `ipaddress`](https://docs.python.org/3.14/library/ipaddress.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Parsing should turn approved log text into structured, validated facts.
- Malformed lines are evidence about data quality and should be counted.
- Strict field validation protects later anomaly summaries from weak input.

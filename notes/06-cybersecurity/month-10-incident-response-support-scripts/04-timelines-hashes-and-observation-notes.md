# 04 - Timelines, Hashes, and Observation Notes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how timelines help incident responders.
- Parse fictional local event fixtures into ordered records.
- Attach hashes and observation notes to collected evidence.
- Distinguish observed facts from analysis or conclusions.
- Write code that sorts events predictably.

## 🧠 Layman Explanation

A timeline is a clean story of "what was seen and when." During an incident, people often remember fragments: an alert fired, a user reported an issue, a log showed a failure, a support ticket was opened. A timeline puts those fragments in order without pretending to know more than the evidence shows.

> Mental model: a timeline should say "we observed this" before it says "we think this means."

## 🌍 Why This Matters

Security work can fail when notes mix facts, guesses, and blame. A Python script can help by parsing timestamps, sorting events, linking them to evidence records, and keeping observations separate from conclusions.

This skill is useful for SOC support, application security reviews, post-incident reviews, DevOps incident handoffs, and compliance-minded reporting.

## 📚 Concept Walkthrough

| Timeline Field | Meaning | Good Habit |
|---|---|---|
| Timestamp | When the event was observed or recorded | Keep timezone context |
| Source | Which fixture or system produced it | Use relative names |
| Summary | What was observed | Keep it factual |
| Evidence hash | Fingerprint of the source file | Use SHA-256 |
| Note type | Fact, question, or next step | Avoid mixing categories |

## 💻 Code Example

```python
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month10-lesson04"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class TimelineEvent:
    timestamp: datetime
    source: str
    note_type: str
    summary: str


def parse_utc(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone information")
    return parsed.astimezone(UTC)


def load_timeline(csv_path: Path) -> list[TimelineEvent]:
    events: list[TimelineEvent] = []
    with csv_path.open(newline="", encoding="utf-8") as file_obj:
        for row in csv.DictReader(file_obj):
            events.append(
                TimelineEvent(
                    timestamp=parse_utc(row["timestamp"]),
                    source=row["source"].strip(),
                    note_type=row["note_type"].strip().lower(),
                    summary=row["summary"].strip(),
                )
            )
    return sorted(events, key=lambda event: (event.timestamp, event.source, event.summary))


def main() -> None:
    root = workspace_temp_base()
    csv_path = root / "timeline.csv"
    csv_path.write_text(
        "timestamp,source,note_type,summary\n"
        "2026-05-05T10:04:00Z,auth.log,fact,Multiple failed logins observed\n"
        "2026-05-05T10:02:00Z,ticket.md,fact,User reported unexpected prompt\n",
        encoding="utf-8",
    )
    for event in load_timeline(csv_path):
        print(event.timestamp.isoformat(), event.source, event.summary)


if __name__ == "__main__":
    main()
```

The parser rejects timestamps without timezone information. That small strictness prevents confusing timeline order later.

## ⚠️ Common Mistakes

- Treating a timestamp without timezone as precise enough for cross-team handoff.
- Sorting timestamps as plain strings after mixing formats.
- Writing "attacker did X" when the evidence only says "login failed."
- Forgetting to preserve the source filename for each event.
- Putting sensitive user details into a broad report summary.

## 💡 Reminder

Write observations first. Save conclusions for humans who have enough evidence and authority to make them.

## 🧼 Clean-Code Lens

- Parse timestamps at the boundary.
- Store timeline events in dataclasses.
- Sort with a stable, explicit key.
- Keep note types simple and documented.
- Make invalid fixture rows fail in a visible way.

## 🧪 Practice Tasks

1. Add an allowed set for note types: `fact`, `question`, and `next-step`.
2. Add a `severity_hint` column and sort high-severity events first within the same timestamp.
3. Write a fixture row with a missing timezone and confirm the parser rejects it.
4. Add a Markdown timeline renderer.
5. Explain why "user reported unexpected prompt" is safer than "user was phished" early in triage.

## ✅ Knowledge Check

1. What does a timeline help responders understand?
2. Why should observed facts be separate from conclusions?
3. Why is timezone information important?
4. What fields make a timeline event reviewable?
5. What should a parser do with malformed timestamps?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: order, context, handoff, gaps
END

QUESTION 2
BEGIN
  CONSIDER: evidence quality, bias, authority, later review
END

QUESTION 3
BEGIN
  CONSIDER: distributed teams, UTC, daylight saving, event order
END

QUESTION 4
BEGIN
  CONSIDER: timestamp, source, summary, note type, evidence link
END

QUESTION 5
BEGIN
  CONSIDER: reject or flag, avoid silent bad data, test fixture
END
```

## 🔗 Resources

- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)

## 🧭 Takeaways

- Timelines organize observed facts.
- Timezone-aware timestamps reduce handoff confusion.
- Sorting should be deterministic and easy to test.
- Reports should distinguish evidence from interpretation.

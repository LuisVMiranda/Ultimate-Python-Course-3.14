# Building Timelines And Incident Summaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Parse simple JSON Lines incident events.
- Sort events into a timeline.
- Separate facts from suspected causes.
- Generate a Markdown handoff summary.

## 🧠 Layman Explanation

An incident timeline is like a flight recorder summary. It lists what happened and when, in order. It should not pretend to know why the plane shook unless the evidence supports that conclusion.

A good timeline helps responders see the shape of the incident: change, symptom, detection, mitigation, and follow-up.

> Key mental model: timelines organize facts; humans still judge root cause.

## 🌍 Why This Matters

During handoff, a new responder needs quick orientation. They need to know when errors started, which service was affected, what was already tried, and which evidence still needs review.

Python is useful here because it can parse structured log lines, sort timestamps, count event types, and write a consistent Markdown note.

## 📚 Concept Walkthrough

| Event Type | Meaning | Handoff Value |
|---|---|---|
| `change` | Something was deployed or configured | Possible correlation |
| `symptom` | User-visible or system-visible failure | Impact evidence |
| `detection` | Alert, report, or dashboard signal | When humans noticed |
| `mitigation` | Action taken to reduce impact | What already happened |
| `note` | Extra context | Follow-up or uncertainty |

## 💻 Code Example

```python
from __future__ import annotations

import json
import unittest
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class IncidentEvent:
    timestamp: datetime
    event_type: str
    service: str
    message: str


def parse_event(line: str) -> IncidentEvent:
    payload = json.loads(line)
    timestamp = datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00"))
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return IncidentEvent(
        timestamp=timestamp,
        event_type=payload["type"],
        service=payload["service"],
        message=payload["message"],
    )


def build_timeline(lines: list[str]) -> list[IncidentEvent]:
    events = [parse_event(line) for line in lines if line.strip()]
    return sorted(events, key=lambda event: event.timestamp)


def render_handoff(incident_id: str, events: list[IncidentEvent]) -> str:
    counts: dict[str, int] = {}
    for event in events:
        counts[event.event_type] = counts.get(event.event_type, 0) + 1

    rows = [
        f"# Incident Handoff: {incident_id}",
        "",
        "## Event Counts",
    ]
    for event_type, count in sorted(counts.items()):
        rows.append(f"- {event_type}: {count}")

    rows.extend(["", "## Timeline"])
    for event in events:
        stamp = event.timestamp.isoformat().replace("+00:00", "Z")
        rows.append(f"- {stamp} [{event.event_type}] {event.service}: {event.message}")

    rows.extend(
        [
            "",
            "## Caution",
            "This timeline lists observed facts. It does not prove root cause by itself.",
        ]
    )
    return "\n".join(rows) + "\n"


class TimelineTests(unittest.TestCase):
    def test_timeline_sorts_events(self) -> None:
        lines = [
            '{"timestamp":"2026-05-04T10:05:00Z","type":"symptom","service":"checkout","message":"errors rise"}',
            '{"timestamp":"2026-05-04T10:01:00Z","type":"change","service":"checkout","message":"release promoted"}',
        ]
        timeline = build_timeline(lines)
        self.assertEqual([event.event_type for event in timeline], ["change", "symptom"])

    def test_handoff_includes_caution(self) -> None:
        timeline = build_timeline(
            ['{"timestamp":"2026-05-04T10:01:00Z","type":"note","service":"checkout","message":"watching"}']
        )
        handoff = render_handoff("INC-2026-0504", timeline)
        self.assertIn("observed facts", handoff)
        self.assertIn("- note: 1", handoff)


if __name__ == "__main__":
    unittest.main()
```

The handoff is intentionally cautious. It lists facts and counts, then warns that the timeline does not prove root cause on its own.

## ⚠️ Common Mistakes

- Writing "caused by deployment" when the evidence only shows "deployment happened before errors."
- Sorting timestamps as plain strings after formats become inconsistent.
- Omitting time zones from incident notes.
- Hiding failed mitigations because they feel embarrassing.
- Mixing private details into a handoff meant for a wider audience.

## 💡 Reminder

A clear timeline can speed up response, but only if it stays honest about uncertainty.

## 🧼 Clean-Code Lens

- Parse timestamps once into `datetime` objects.
- Keep rendering separate from parsing.
- Use stable headings so responders know where to look.
- Add caution text when evidence may be misread.
- Keep event-type vocabulary small enough to review.

## 🧪 Practice Tasks

1. Add an `actor` field and decide whether it should be redacted.
2. Add a validation rule for supported event types.
3. Add a `first_seen` and `last_seen` summary section.
4. Add tests for events with timezone offsets.
5. Add a note field for "unknowns that still need investigation."

## ✅ Knowledge Check

1. Why should timelines avoid claiming root cause too early?
2. Why does the parser normalize `Z` timestamps?
3. What does the event count section help a responder see?
4. Why should parsing and Markdown rendering be separate functions?
5. What risk appears when handoff notes include private hostnames or user data?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: facts versus correlation, timezone-aware timestamps
  CONSIDER: event counts, rendering boundary, private details
  WATCH: timeline order supports investigation but does not replace judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: datetime](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Atlassian Incident Management: Incident postmortems](https://www.atlassian.com/incident-management/postmortem)

## 🧭 Takeaways

- Timelines should make incident facts easier to review.
- Root-cause language needs stronger evidence than time order alone.
- Markdown handoffs should be predictable, cautious, and useful.


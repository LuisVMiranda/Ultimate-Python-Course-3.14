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

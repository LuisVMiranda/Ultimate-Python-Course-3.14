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
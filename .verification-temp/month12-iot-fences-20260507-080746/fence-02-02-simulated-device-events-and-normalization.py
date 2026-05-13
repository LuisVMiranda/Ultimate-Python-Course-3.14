import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


BLOCKED_LABEL_PARTS = ("serial", "device-id", "ip-", "lab-", "room-")


@dataclass(frozen=True)
class Reading:
    device_label: str
    timestamp: float
    temperature_c: float
    battery_percent: int | None = None


@dataclass(frozen=True)
class ParseResult:
    reading: Reading | None
    error: str | None = None


def load_events(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("event file must contain a JSON list")
    events: list[dict[str, Any]] = []
    for item in raw:
        if isinstance(item, dict):
            events.append(item)
    return events


def normalize_temperature(value: object, unit: object) -> float:
    if not isinstance(value, int | float):
        raise ValueError("temperature must be numeric")
    if unit == "C":
        celsius = float(value)
    elif unit == "F":
        celsius = (float(value) - 32.0) * 5.0 / 9.0
    else:
        raise ValueError("unit must be C or F")
    if not -40.0 <= celsius <= 85.0:
        raise ValueError("temperature outside teaching sensor range")
    return round(celsius, 2)


def parse_event(event: dict[str, Any]) -> ParseResult:
    label = event.get("device_label")
    timestamp = event.get("timestamp")
    battery = event.get("battery_percent")
    if not isinstance(label, str) or not label.strip():
        return ParseResult(None, "missing fictional device label")
    if any(part in label.lower() for part in BLOCKED_LABEL_PARTS):
        return ParseResult(None, "label looks too specific for a public capstone")
    if not isinstance(timestamp, int | float) or timestamp < 0:
        return ParseResult(None, "timestamp must be a non-negative number")
    if battery is not None and (not isinstance(battery, int) or not 0 <= battery <= 100):
        return ParseResult(None, "battery_percent must be an integer from 0 to 100")
    try:
        temperature_c = normalize_temperature(event.get("temperature"), event.get("unit"))
    except ValueError as exc:
        return ParseResult(None, str(exc))
    return ParseResult(Reading(label.strip(), float(timestamp), temperature_c, battery), None)


def summarize_events(events: list[dict[str, Any]]) -> str:
    accepted = 0
    rejected: list[str] = []
    for event in events:
        result = parse_event(event)
        if result.reading is None:
            rejected.append(result.error or "unknown error")
        else:
            accepted += 1
    return f"accepted={accepted}; rejected={len(rejected)}; reasons={sorted(set(rejected))}"


if __name__ == "__main__":
    sample = [
        {"device_label": "greenhouse-a", "timestamp": 10, "temperature": 22.5, "unit": "C", "battery_percent": 92},
        {"device_label": "freezer-demo", "timestamp": 12, "temperature": 41.0, "unit": "F"},
        {"device_label": "room-104", "timestamp": 13, "temperature": 20, "unit": "C"},
    ]
    print(summarize_events(sample))

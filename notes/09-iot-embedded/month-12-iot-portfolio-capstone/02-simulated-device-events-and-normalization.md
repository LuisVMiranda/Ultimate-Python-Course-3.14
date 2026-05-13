# Simulated Device Events And Normalization

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Load simulated device events from local JSON.
- Validate required fields before using readings.
- Normalize supported temperature units into Celsius.
- Reject suspicious identifiers, unsupported units, stale shapes, and unrealistic values.

## 🧠 Layman Explanation

Device readings are like forms handed in by many people. Some forms are complete, some are missing boxes, some use the wrong unit, and some contain values that cannot be true. Normalization is the front-desk habit of turning acceptable forms into one standard format before anyone makes a decision.

> Key mental model: never let every device invent its own language inside your monitoring logic.

The capstone will accept local fake readings, not live network messages. Even fake readings should be treated as untrusted input because this teaches the same habit used for real systems.

## 🌍 Why This Matters

In real jobs, data quality problems often look boring until they cause expensive decisions. A freezer might report Fahrenheit while another reports Celsius. A device might send `"temp"` instead of `"temperature"`. A payload might include a real room number or exact location that should not appear in a public report. Good IoT software rejects or sanitizes early.

| Field | Example | Rule |
|---|---|---|
| `device_label` | `greenhouse-a` | Fictional label only, no exact location or serial number |
| `timestamp` | `120.0` | Non-negative number from the simulated clock |
| `temperature` | `23.4` | Numeric and within a teaching range |
| `unit` | `C` or `F` | Convert supported units into Celsius |
| `battery_percent` | `88` | Optional, but if present must be 0 through 100 |

## 📚 Concept Walkthrough

Validation asks, "Can this data be trusted enough to enter the system?" Normalization asks, "Can the rest of the program use one predictable shape?"

This lesson uses a small result object instead of throwing an exception for every rejected reading. That makes batch processing easier because the program can accept good readings, list rejected ones, and write a useful report.

The internal `Reading` dataclass stores Celsius only. That keeps the monitor simple. Alert rules should not need to remember which device used which unit.

## 💻 Code Example

```python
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
```

This example rejects the label `room-104` because a public portfolio project should not train learners to expose exact locations or real asset labels.

## ⚠️ Common Mistakes

- Converting units after alert rules have already run.
- Accepting every JSON key because the file is local.
- Using `float()` on any value without checking whether the value is sensible.
- Letting one bad event crash an entire batch when the report could list rejected events.
- Including exact locations, IP-like labels, serial numbers, or real customer names in examples.

## 💡 Reminder

Normalize early so the rest of the program can stay simple.

## 🧼 Clean-Code Lens

- Keep `load_events` responsible only for file shape.
- Keep `parse_event` responsible for one event.
- Keep unit conversion in a dedicated function.
- Return rejection reasons that a learner or operator can act on.
- Store one internal unit so monitoring rules stay small.

## 🧪 Practice Tasks

1. Add support for Kelvin as a thought exercise, then list why a production system would need stricter calibration records.
2. Add a validation rule that rejects timestamps too far in the future of a fake clock.
3. Add a rule that warns on low battery without rejecting the reading.
4. Create a sample JSON list with two accepted readings and two rejected readings.
5. Write a README sentence explaining why fictional labels are used.

## ✅ Knowledge Check

1. What is the difference between validation and normalization?
2. Why does the internal `Reading` store Celsius only?
3. Why should local JSON still be treated as untrusted input?
4. What is risky about exact room labels in a portfolio report?
5. Why does the parser return a result object instead of immediately stopping the batch?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: accept or reject, then convert to standard shape
END

CHECK 2
BEGIN
  CONSIDER: simpler alert rules, one unit, fewer branches
END

CHECK 3
BEGIN
  CONSIDER: corrupted files, copied examples, future adapters
END

CHECK 4
BEGIN
  CONSIDER: privacy, physical security, customer confidentiality
END

CHECK 5
BEGIN
  CONSIDER: batch processing, partial success, report rejected reasons
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)

## 🧭 Takeaways

- Device events need quality gates before monitoring rules.
- One internal data shape keeps the capstone teachable and testable.
- Fictional labels are a deliberate privacy and safety habit.

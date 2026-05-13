# Connected Monitoring System Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local-only connected monitoring system capstone.
- Combine event loading, validation, normalization, monitoring, reporting, and tests.
- Run the capstone in demo mode or deterministic test mode.
- Present the project honestly as a simulated IoT portfolio project.

## 🧠 Layman Explanation

This capstone is a miniature control room. Fake devices send readings from a local file. The control room checks the readings, keeps recent status, marks anything that needs attention, and writes a clean report. Nothing connects to real devices or the internet.

> Key mental model: a portfolio capstone should prove the workflow end to end while keeping the real-world boundary visible.

The system is intentionally conservative. It rejects suspicious data, uses fictional labels, avoids real alert delivery, keeps memory bounded, and gives tests a fake clock.

## 🌍 Why This Matters

This project ties together the IoT and Embedded realm. It shows device-thinking without needing hardware: careful loops, validation, calibration-like normalization, messaging boundaries, offline thinking, actuator caution, power-aware pacing, privacy, deployment discipline, and testable design.

| Capstone part | Course skill demonstrated |
|---|---|
| Local JSON event file | Simulated device input and safe file handling |
| `parse_event` | Validation, normalization, and privacy filtering |
| `LocalMonitor` | Bounded state and heartbeat checks |
| `write_report` | Privacy-safe communication |
| `run_demo` | Portfolio-friendly default behavior |
| `--test` | Deterministic quality gate |

## 📚 Concept Walkthrough

The capstone script has two modes:

- Default demo mode creates local fake events and writes a local report.
- `--test` mode runs deterministic unit tests.

The program avoids live network operations, shell commands, real device identifiers, exact locations, credentials, broker URLs, and unbounded loops. A production version would need secure device identity, encrypted transport, authenticated broker or API access, secrets management, alert delivery, audit logging, retention policy, staged deployment, hardware safety review, and operational monitoring.

## 💻 Code Example

```python
import argparse
import json
import unittest
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


BLOCKED_LABEL_PARTS = ("serial", "device-id", "ip-", "lab-", "room-", "password", "token")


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


@dataclass(frozen=True)
class DeviceStatus:
    label: str
    state: str
    reason: str


@dataclass
class LocalMonitor:
    stale_after_seconds: float = 60.0
    hot_celsius: float = 30.0
    windows: dict[str, deque[Reading]] = field(default_factory=dict)

    def ingest(self, reading: Reading) -> None:
        self.windows.setdefault(reading.device_label, deque(maxlen=5)).append(reading)

    def status_for(self, label: str, now: float) -> DeviceStatus:
        readings = self.windows.get(label)
        if not readings:
            return DeviceStatus(label, "unknown", "no accepted readings")
        latest = readings[-1]
        age = now - latest.timestamp
        if age > self.stale_after_seconds:
            return DeviceStatus(label, "stale", f"latest reading is {age:.1f}s old")
        if latest.battery_percent is not None and latest.battery_percent < 20:
            return DeviceStatus(label, "warning", "battery is below 20 percent")
        if latest.temperature_c >= self.hot_celsius:
            return DeviceStatus(label, "warning", "temperature is above teaching threshold")
        return DeviceStatus(label, "ok", "latest reading is recent and normal")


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
    cleaned_label = label.strip().lower()
    if any(part in cleaned_label for part in BLOCKED_LABEL_PARTS):
        return ParseResult(None, "label contains sensitive-looking detail")
    if not isinstance(timestamp, int | float) or timestamp < 0:
        return ParseResult(None, "timestamp must be a non-negative number")
    if battery is not None and (not isinstance(battery, int) or not 0 <= battery <= 100):
        return ParseResult(None, "battery_percent must be an integer from 0 to 100")
    try:
        temperature_c = normalize_temperature(event.get("temperature"), event.get("unit"))
    except ValueError as exc:
        return ParseResult(None, str(exc))
    return ParseResult(Reading(cleaned_label, float(timestamp), temperature_c, battery), None)


def load_events(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("event file must contain a JSON list")
    return [item for item in raw if isinstance(item, dict)]


def build_statuses(events: list[dict[str, Any]], expected_labels: list[str], now: float) -> tuple[list[DeviceStatus], list[str]]:
    monitor = LocalMonitor(stale_after_seconds=40.0)
    rejected: list[str] = []
    for event in events:
        result = parse_event(event)
        if result.reading is None:
            rejected.append(result.error or "unknown parse error")
        else:
            monitor.ingest(result.reading)
    statuses = [monitor.status_for(label, now) for label in expected_labels]
    return statuses, rejected


def write_report(path: Path, statuses: list[DeviceStatus], rejected: list[str]) -> None:
    counts: dict[str, int] = {}
    for status in statuses:
        counts[status.state] = counts.get(status.state, 0) + 1
    lines = [
        "# Connected Monitoring System Report",
        "",
        "Simulation boundary: local fake readings only; no hardware, broker, cloud, credentials, or real alerts.",
        "",
        "## Summary",
    ]
    for state in sorted(counts):
        lines.append(f"- {state}: {counts[state]}")
    lines.append(f"- rejected readings: {len(rejected)}")
    lines.extend(["", "## Attention Needed"])
    attention = [status for status in statuses if status.state in {"warning", "stale", "unknown"}]
    if not attention:
        lines.append("- none")
    for status in attention:
        lines.append(f"- {status.label}: {status.state} - {status.reason}")
    if rejected:
        lines.extend(["", "## Rejection Reasons"])
        for reason in sorted(set(rejected)):
            lines.append(f"- {reason}: {rejected.count(reason)}")
    lines.extend(["", "## Production Gaps", "- add authenticated transport, device identity, secure storage, alert delivery, audit logs, staged rollout, and hardware safety review"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def create_demo_events(path: Path) -> None:
    events = [
        {"device_label": "greenhouse-a", "timestamp": 100.0, "temperature": 22.5, "unit": "C", "battery_percent": 91},
        {"device_label": "freezer-demo", "timestamp": 55.0, "temperature": 40.0, "unit": "F", "battery_percent": 80},
        {"device_label": "pump-demo", "timestamp": 98.0, "temperature": 21.0, "unit": "C", "battery_percent": 12},
        {"device_label": "room-104", "timestamp": 99.0, "temperature": 20.0, "unit": "C"},
        {"device_label": "greenhouse-b", "timestamp": 97.0, "temperature": 91.0, "unit": "C"},
    ]
    path.write_text(json.dumps(events, indent=2), encoding="utf-8")


def run_demo(workspace: Path) -> Path:
    workspace.mkdir(parents=True, exist_ok=True)
    event_path = workspace / "simulated-events.json"
    report_path = workspace / "connected-monitoring-report.md"
    create_demo_events(event_path)
    statuses, rejected = build_statuses(load_events(event_path), ["greenhouse-a", "freezer-demo", "pump-demo", "greenhouse-b"], now=101.0)
    write_report(report_path, statuses, rejected)
    return report_path


class CapstoneTests(unittest.TestCase):
    def test_normalizes_fahrenheit(self) -> None:
        result = parse_event({"device_label": "freezer-demo", "timestamp": 1, "temperature": 41, "unit": "F"})
        self.assertIsNotNone(result.reading)
        self.assertEqual(result.reading.temperature_c if result.reading else None, 5.0)

    def test_rejects_sensitive_label(self) -> None:
        result = parse_event({"device_label": "room-104", "timestamp": 1, "temperature": 20, "unit": "C"})
        self.assertIsNone(result.reading)
        self.assertIn("sensitive", result.error or "")

    def test_builds_warning_and_stale_statuses(self) -> None:
        events = [
            {"device_label": "pump-demo", "timestamp": 10, "temperature": 20, "unit": "C", "battery_percent": 10},
            {"device_label": "freezer-demo", "timestamp": 1, "temperature": 40, "unit": "F"},
        ]
        statuses, rejected = build_statuses(events, ["pump-demo", "freezer-demo"], now=50)
        self.assertEqual(rejected, [])
        self.assertEqual([status.state for status in statuses], ["warning", "stale"])

    def test_report_contains_boundary_and_rejections(self) -> None:
        path = Path("capstone-report-test.example.md")
        try:
            write_report(path, [DeviceStatus("greenhouse-a", "ok", "normal")], ["bad unit"])
            text = path.read_text(encoding="utf-8")
            self.assertIn("Simulation boundary", text)
            self.assertIn("bad unit", text)
            self.assertNotIn("password", text.lower())
        finally:
            path.unlink(missing_ok=True)

    def test_demo_writes_report(self) -> None:
        workspace = Path("capstone-demo-test.example")
        report_path = run_demo(workspace)
        try:
            text = report_path.read_text(encoding="utf-8")
            self.assertIn("Connected Monitoring System Report", text)
            self.assertIn("rejected readings", text)
        finally:
            for child in workspace.glob("*"):
                child.unlink(missing_ok=True)
            workspace.rmdir()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local connected monitoring capstone.")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    parser.add_argument("--workspace", default="connected-monitoring-demo", help="local folder for demo files")
    args = parser.parse_args()
    if args.test:
        unittest.main(argv=["connected-monitoring-capstone"], exit=False)
        return
    report_path = run_demo(Path(args.workspace))
    print(f"Wrote local simulation report to {report_path}")


if __name__ == "__main__":
    main()
```

Run demo mode to create a local report. Run test mode to prove the capstone behavior.

## ⚠️ Common Mistakes

- Adding a real MQTT broker, webhook, email sender, or cloud endpoint to a beginner capstone without security design.
- Hiding production limitations because the local demo looks polished.
- Writing full raw payloads into the report.
- Letting bad readings stop the whole monitoring batch.
- Using real time sleeps instead of fake timestamps in tests.
- Calling the capstone "safe for hardware" because Python unit tests pass.

## 💡 Reminder

This is a strong portfolio project because it is clear, tested, and honest. It is not a production IoT platform.

## 🧼 Clean-Code Lens

- Keep input parsing, monitoring, report writing, demo setup, and CLI handling separate.
- Keep side effects at the edges: local file reads and writes happen in named functions.
- Keep tests deterministic and local.
- Use explicit dataclasses for internal records.
- Keep labels fictional and sanitized.
- Keep production gaps visible in report text and portfolio notes.

## 🧪 Practice Tasks

1. Add a `cold_celsius` warning rule for freezer devices.
2. Add a `status-counts.json` output file for dashboards, but keep it local.
3. Add a test for unsupported units.
4. Add a fake event with a bad battery percentage and confirm it is rejected.
5. Write a portfolio README section with "What it does," "How to run," "What is simulated," and "Production next steps."

## ✅ Knowledge Check

1. Why does the capstone default to a local demo instead of real network messaging?
2. Why does `build_statuses` return both statuses and rejected reasons?
3. What makes `--test` useful for a portfolio reviewer?
4. What production features would be needed before real alert delivery?
5. Why should passing this capstone not be described as physical hardware safety proof?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: credentials, broker trust, network safety, beginner boundary
END

CHECK 2
BEGIN
  CONSIDER: accepted path, rejected path, transparent report
END

CHECK 3
BEGIN
  CONSIDER: deterministic evidence, local verification, code quality
END

CHECK 4
BEGIN
  CONSIDER: authentication, authorization, rate limits, audit logs, operator workflow
END

CHECK 5
BEGIN
  CONSIDER: wiring, relays, power, physical environment, hardware review
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [MQTT Version 5.0 standard](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)

## 🧭 Takeaways

- The capstone proves a local end-to-end monitoring workflow.
- Good IoT portfolio work names simulation boundaries and production gaps.
- Testable, privacy-aware, local-first design is a professional foundation for future hardware work.

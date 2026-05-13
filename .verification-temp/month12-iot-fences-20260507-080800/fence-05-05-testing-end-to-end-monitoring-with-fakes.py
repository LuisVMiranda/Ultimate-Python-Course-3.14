import unittest
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Reading:
    device_label: str
    timestamp: float
    temperature_c: float
    battery_percent: int | None = None


@dataclass
class Monitor:
    windows: dict[str, deque[Reading]] = field(default_factory=dict)

    def ingest(self, reading: Reading) -> None:
        self.windows.setdefault(reading.device_label, deque(maxlen=3)).append(reading)

    def state_for(self, label: str, now: float) -> str:
        readings = self.windows.get(label)
        if not readings:
            return "unknown"
        latest = readings[-1]
        if now - latest.timestamp > 30:
            return "stale"
        if latest.temperature_c >= 30 or (latest.battery_percent is not None and latest.battery_percent < 20):
            return "warning"
        return "ok"


def write_report(path: Path, states: dict[str, str]) -> None:
    lines = ["# Local Test Report", "This report uses fake devices only."]
    for label, state in sorted(states.items()):
        lines.append(f"- {label}: {state}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class MonitoringTests(unittest.TestCase):
    def test_recent_normal_reading_is_ok(self) -> None:
        monitor = Monitor()
        monitor.ingest(Reading("greenhouse-a", 10.0, 22.0, 80))
        self.assertEqual(monitor.state_for("greenhouse-a", now=15.0), "ok")

    def test_old_reading_is_stale(self) -> None:
        monitor = Monitor()
        monitor.ingest(Reading("freezer-demo", 10.0, 4.0, 95))
        self.assertEqual(monitor.state_for("freezer-demo", now=45.5), "stale")

    def test_low_battery_is_warning(self) -> None:
        monitor = Monitor()
        monitor.ingest(Reading("pump-demo", 20.0, 21.0, 12))
        self.assertEqual(monitor.state_for("pump-demo", now=21.0), "warning")

    def test_report_is_local_and_readable(self) -> None:
        report_path = Path("test-monitor-report.example.md")
        try:
            write_report(report_path, {"greenhouse-a": "ok", "freezer-demo": "stale"})
            text = report_path.read_text(encoding="utf-8")
            self.assertIn("fake devices only", text)
            self.assertNotIn("password", text.lower())
        finally:
            report_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()

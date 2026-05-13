from collections import deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Reading:
    device_label: str
    timestamp: float
    temperature_c: float
    battery_percent: int | None = None


@dataclass
class DeviceWindow:
    readings: deque[Reading] = field(default_factory=lambda: deque(maxlen=5))


@dataclass(frozen=True)
class DeviceStatus:
    label: str
    state: str
    reason: str


class LocalMonitor:
    def __init__(self, stale_after_seconds: float = 60.0, hot_celsius: float = 30.0) -> None:
        self.stale_after_seconds = stale_after_seconds
        self.hot_celsius = hot_celsius
        self._windows: dict[str, DeviceWindow] = {}

    def ingest(self, reading: Reading) -> None:
        window = self._windows.setdefault(reading.device_label, DeviceWindow())
        window.readings.append(reading)

    def status_for(self, label: str, now: float) -> DeviceStatus:
        window = self._windows.get(label)
        if window is None or not window.readings:
            return DeviceStatus(label, "unknown", "no accepted readings")
        latest = window.readings[-1]
        age = now - latest.timestamp
        if age > self.stale_after_seconds:
            return DeviceStatus(label, "stale", f"latest reading is {age:.1f}s old")
        if latest.battery_percent is not None and latest.battery_percent < 20:
            return DeviceStatus(label, "warning", "battery is below 20 percent")
        if latest.temperature_c >= self.hot_celsius:
            return DeviceStatus(label, "warning", "temperature is above teaching threshold")
        return DeviceStatus(label, "ok", "latest reading is recent and normal")

    def all_statuses(self, expected_labels: list[str], now: float) -> list[DeviceStatus]:
        return [self.status_for(label, now) for label in expected_labels]


if __name__ == "__main__":
    monitor = LocalMonitor(stale_after_seconds=20.0)
    monitor.ingest(Reading("greenhouse-a", timestamp=100.0, temperature_c=21.5, battery_percent=88))
    monitor.ingest(Reading("freezer-demo", timestamp=70.0, temperature_c=3.0, battery_percent=95))
    for status in monitor.all_statuses(["greenhouse-a", "freezer-demo", "unknown-demo"], now=105.0):
        print(f"{status.label}: {status.state} - {status.reason}")

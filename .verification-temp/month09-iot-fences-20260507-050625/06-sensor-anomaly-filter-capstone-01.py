import argparse
import json
import unittest
from collections import deque
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path
from statistics import fmean
from typing import Any


class Status(StrEnum):
    ACCEPTED = "accepted"
    SUSPICIOUS = "suspicious"
    ANOMALOUS = "anomalous"
    REJECTED = "rejected"


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class FilterDecision:
    status: Status
    reason: str
    reading: SensorReading | None = None


@dataclass
class RollingFilter:
    sensor_kind: str
    unit: str
    max_values: int
    min_history: int
    max_delta: float
    values: deque[float] = field(init=False)

    def __post_init__(self) -> None:
        if not 1 <= self.min_history <= self.max_values <= 20:
            raise ValueError("history settings must be positive and bounded")
        if self.max_delta <= 0:
            raise ValueError("max_delta must be positive")
        self.values = deque(maxlen=self.max_values)

    def classify(self, reading: SensorReading) -> FilterDecision:
        if reading.sensor_kind != self.sensor_kind or reading.unit != self.unit:
            raise ValueError("reading does not match this rolling filter")
        if len(self.values) < self.min_history:
            self.values.append(reading.value)
            return FilterDecision(Status.ACCEPTED, "warming up local baseline", reading)

        baseline = fmean(self.values)
        if abs(reading.value - baseline) > self.max_delta:
            return FilterDecision(Status.ANOMALOUS, "outside local rolling baseline", reading)

        self.values.append(reading.value)
        return FilterDecision(Status.ACCEPTED, "inside local rolling baseline", reading)


RANGES: dict[tuple[str, str], tuple[float, float]] = {
    ("temperature", "celsius"): (-40.0, 85.0),
    ("humidity", "percent"): (0.0, 100.0),
    ("battery", "volt"): (0.0, 5.5),
}


@dataclass
class SensorAnomalyFilter:
    filters: dict[tuple[str, str], RollingFilter] = field(default_factory=dict)
    decisions: list[FilterDecision] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.filters:
            self.filters = {
                ("temperature", "celsius"): RollingFilter("temperature", "celsius", 5, 3, 5.0),
                ("humidity", "percent"): RollingFilter("humidity", "percent", 5, 3, 12.0),
                ("battery", "volt"): RollingFilter("battery", "volt", 5, 2, 0.8),
            }

    def process(self, message: dict[str, Any]) -> FilterDecision:
        try:
            reading = normalize_message(message)
            range_decision = validate_range(reading)
            if range_decision.status is not Status.ACCEPTED:
                self.decisions.append(range_decision)
                return range_decision
            decision = self.filters[(reading.sensor_kind, reading.unit)].classify(reading)
        except (KeyError, TypeError, ValueError) as exc:
            decision = FilterDecision(Status.REJECTED, str(exc), None)

        self.decisions.append(decision)
        return decision


def normalize_message(message: dict[str, Any]) -> SensorReading:
    required = {"sensor_kind", "value", "unit", "sampled_at"}
    missing = required.difference(message)
    if missing:
        raise ValueError(f"missing required keys: {sorted(missing)}")

    sensor_kind = str(message["sensor_kind"]).strip().lower()
    unit = str(message["unit"]).strip().lower()
    value = float(message["value"])
    sampled_at = float(message["sampled_at"])

    if sampled_at < 0:
        raise ValueError("sampled_at cannot be negative")

    if sensor_kind == "temperature" and unit == "fahrenheit":
        value = (value - 32.0) * 5.0 / 9.0
        unit = "celsius"

    if (sensor_kind, unit) not in RANGES:
        raise ValueError("unsupported sensor kind or unit")

    return SensorReading(sensor_kind, value, unit, sampled_at)


def validate_range(reading: SensorReading) -> FilterDecision:
    low, high = RANGES[(reading.sensor_kind, reading.unit)]
    if not low <= reading.value <= high:
        return FilterDecision(Status.REJECTED, "outside physical teaching range", reading)
    if reading.sensor_kind == "temperature" and reading.value >= 75.0:
        return FilterDecision(Status.SUSPICIOUS, "near upper temperature operating limit", reading)
    return FilterDecision(Status.ACCEPTED, "inside physical teaching range", reading)


def build_report(filter_: SensorAnomalyFilter) -> dict[str, object]:
    counts = {status.value: 0 for status in Status}
    reasons: list[str] = []
    for decision in filter_.decisions:
        counts[decision.status.value] += 1
        if decision.reason not in reasons:
            reasons.append(decision.reason)

    return {
        "device_label": "demo-device",
        "location_label": "simulation-zone",
        "counts": counts,
        "reasons": reasons,
        "privacy_note": "Local simulation only; no real device IDs, exact locations, broker URLs, serial ports, IP addresses, or credentials.",
        "hardware_note": "Passing this filter does not prove physical wiring, calibration, or actuator safety.",
    }


def write_report(report: dict[str, object], path: Path) -> Path:
    if path.is_absolute():
        raise ValueError("report path must be relative for this local demo")
    lower_path = str(path).lower()
    banned = ["password", "secret", "token", "mqtt://", "serial", "real-device", "home-address"]
    if any(fragment in lower_path for fragment in banned):
        raise ValueError("report path contains sensitive-looking text")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return path


def demo(report_path: Path) -> Path:
    filter_ = SensorAnomalyFilter()
    messages = [
        {"sensor_kind": "temperature", "value": 70.0, "unit": "fahrenheit", "sampled_at": 1},
        {"sensor_kind": "temperature", "value": 21.5, "unit": "celsius", "sampled_at": 2},
        {"sensor_kind": "temperature", "value": 22.0, "unit": "celsius", "sampled_at": 3},
        {"sensor_kind": "temperature", "value": 36.0, "unit": "celsius", "sampled_at": 4},
        {"sensor_kind": "humidity", "value": 45.0, "unit": "percent", "sampled_at": 5},
        {"sensor_kind": "humidity", "value": 140.0, "unit": "percent", "sampled_at": 6},
        {"sensor_kind": "battery", "value": 3.7, "unit": "volt", "sampled_at": 7},
        {"sensor_kind": "battery", "value": 2.6, "unit": "volt", "sampled_at": 8},
    ]
    for message in messages:
        filter_.process(message)
    return write_report(build_report(filter_), report_path)


class SensorAnomalyFilterTests(unittest.TestCase):
    def test_missing_key_is_rejected(self) -> None:
        filter_ = SensorAnomalyFilter()
        decision = filter_.process({"sensor_kind": "temperature", "value": 21.0})
        self.assertEqual(decision.status, Status.REJECTED)

    def test_fahrenheit_is_normalized(self) -> None:
        reading = normalize_message({"sensor_kind": "temperature", "value": 68.0, "unit": "fahrenheit", "sampled_at": 1})
        self.assertEqual(reading.unit, "celsius")
        self.assertAlmostEqual(reading.value, 20.0)

    def test_impossible_humidity_is_rejected(self) -> None:
        filter_ = SensorAnomalyFilter()
        decision = filter_.process({"sensor_kind": "humidity", "value": 140.0, "unit": "percent", "sampled_at": 1})
        self.assertEqual(decision.status, Status.REJECTED)

    def test_jump_is_anomalous_after_warmup(self) -> None:
        filter_ = SensorAnomalyFilter()
        for value in [20.0, 20.5, 21.0]:
            filter_.process({"sensor_kind": "temperature", "value": value, "unit": "celsius", "sampled_at": value})
        decision = filter_.process({"sensor_kind": "temperature", "value": 35.0, "unit": "celsius", "sampled_at": 4})
        self.assertEqual(decision.status, Status.ANOMALOUS)

    def test_rolling_memory_stays_bounded(self) -> None:
        filter_ = SensorAnomalyFilter()
        for index in range(10):
            filter_.process({"sensor_kind": "humidity", "value": 40.0 + index * 0.1, "unit": "percent", "sampled_at": index})
        humidity_filter = filter_.filters[("humidity", "percent")]
        self.assertLessEqual(len(humidity_filter.values), humidity_filter.max_values)

    def test_report_omits_sensitive_details(self) -> None:
        path = demo(Path(".verification-temp/iot-month09-capstone-tests/report.json"))
        text = path.read_text(encoding="utf-8").lower()
        self.assertIn("local simulation", text)
        self.assertNotIn("password", text)
        self.assertNotIn("mqtt://", text)
        self.assertNotIn("192.168", text)
        self.assertNotIn("room 101", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a simulated edge sensor anomaly filter.")
    parser.add_argument("--test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--report", default=".verification-temp/iot-month09-capstone/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["sensor-anomaly-filter"], exit=False)
        return

    path = demo(Path(args.report))
    print(f"Wrote sensor anomaly filter report to {path}")


if __name__ == "__main__":
    main()

# Sensor Anomaly Filter Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine schema validation, unit normalization, bounded baselines, anomaly rules, and report writing.
- Build a simulated sensor anomaly filter that never touches real hardware by default.
- Run deterministic tests for invalid messages, range boundaries, anomaly detection, bounded memory, and report privacy.
- Explain what must change before connecting the pattern to real devices, brokers, serial ports, or actuators.

## 🧠 Layman Explanation

This capstone is a careful checkpoint for sensor data. Each simulated message must show its ID badge, speak in known units, stay inside possible ranges, and pass a recent-context check before the report treats it as normal.

> Key mental model: a sensor anomaly filter is a gatekeeper, not a fortune teller.

## 🌍 Why This Matters

A portfolio-ready IoT filter should prove that you can protect downstream systems from noisy or broken telemetry. This project demonstrates defensive contracts, lightweight local memory, false-positive awareness, report privacy, deterministic tests, and clear boundaries for future hardware work.

| Capstone part | Professional habit |
|---|---|
| `normalize_message` | Treat outside data as untrusted |
| `validate_range` | Reject impossible physical values |
| `RollingFilter` | Keep local history bounded |
| `SensorAnomalyFilter` | Separate validation from reporting |
| `build_report` | Preserve evidence without leaking secrets |
| `--test` mode | Make behavior reproducible |

## 📚 Concept Walkthrough

The capstone has six layers:

1. Simulated messages stand in for future device payloads.
2. Schema validation rejects incomplete or ambiguous data.
3. Unit normalization converts Fahrenheit into Celsius.
4. Range checks reject impossible teaching values.
5. Rolling filters flag sudden jumps after a warm-up period.
6. The report summarizes decisions locally without real identifiers.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Connecting the capstone to real hardware before software tests and physical review exist.
- Treating an anomaly as proof of danger without context.
- Letting anomalous values poison the rolling baseline.
- Writing reports that include real locations, broker URLs, device IDs, credentials, or serial ports.
- Forgetting that edge filtering complements, but does not replace, downstream monitoring.

## 💡 Reminder

A sensor anomaly filter should reduce noise, preserve evidence, and stay humble about what software can prove.

## 🧼 Clean-Code Lens

- Keep input normalization, range checks, rolling filters, and report writing separate.
- Use bounded `deque` objects for recent history.
- Keep all demos local and simulation-only.
- Write deterministic tests before considering adapters for real devices.

## 🧪 Practice Tasks

1. Add a `pressure` sensor with range validation and a rolling threshold.
2. Add a `filter_version` field to the report.
3. Add a command-line option for the temperature anomaly threshold.
4. Draft a hardware-readiness checklist covering calibration, wiring, credentials, network boundaries, data retention, alert policy, and actuator safety.

## ✅ Knowledge Check

1. Which function turns untrusted messages into `SensorReading` objects?
2. Why does the capstone keep range validation separate from rolling anomaly checks?
3. What keeps each rolling filter bounded?
4. Why does the report include a hardware note?
5. What must be reviewed before connecting this pattern to real devices?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: normalize_message, contract versus context, deque maxlen, simulation limits, deployment checklist
  WATCH: treating anomaly detection as hardware approval
END

PRACTICE
BEGIN
  CONSIDER: new RANGES entry, report metadata, argparse threshold, calibration and safety review
  WATCH: adding live broker, serial, GPIO, credentials, or exact locations
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: statistics.fmean](https://docs.python.org/3.14/library/statistics.html#statistics.fmean)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone validates structure, units, ranges, and local behavior separately.
- Bounded baselines keep the filter lightweight enough for constrained-device thinking.
- Privacy-safe reports and deterministic tests make the project portfolio-friendly without claiming hardware readiness.

# Low-Duty-Cycle Monitor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine configuration validation, fake-clock scheduling, bounded memory, battery-aware mode, and local reporting.
- Build a simulated low-duty-cycle monitor that never touches real hardware by default.
- Run deterministic tests for sampling cadence, low-battery pacing, memory bounds, validation, and report privacy.
- Explain what must change before using the pattern with real devices.

## 🧠 Layman Explanation

This capstone is a careful monitor that wakes only when useful, takes a simulated reading, keeps a small recent window, slows down when the battery is low, and writes a safe local report.

> Key mental model: a low-duty-cycle monitor treats rest as part of the design, not as an afterthought.

## 🌍 Why This Matters

A portfolio IoT project should show more than "read a sensor in a loop." This capstone demonstrates scheduling discipline, bounded memory, testable timing, safe configuration, and privacy-aware reporting.

| Capstone part | Professional habit |
|---|---|
| `MonitorConfig` | Power behavior is visible and validated |
| `FakeClock` | Timing behavior is deterministic in tests |
| `ReadingWindow` | Recent history is bounded |
| `SimulatedSensor` | Hardware boundary is replaceable |
| `run_monitor_cycle` | Sampling policy is testable |
| JSON report | Local evidence avoids private details |
| `--test` mode | Behavior is reproducible |

## 📚 Concept Walkthrough

The capstone has seven layers:

1. Configuration sets sample interval, low-battery threshold, work window, and memory limit.
2. Validation rejects unsafe intervals, impossible voltages, and sensitive-looking report paths.
3. A fake clock controls elapsed time.
4. A simulated sensor returns demo readings.
5. A bounded window stores only recent readings.
6. The monitor cycle decides whether to rest or sample.
7. The report summarizes local behavior without real identifiers.

## 💻 Code Example

```python
import argparse
import json
import unittest
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class MonitorConfig:
    sample_interval_seconds: float = 30.0
    low_power_multiplier: float = 3.0
    low_battery_volt: float = 3.3
    work_window_seconds: float = 2.0
    max_recent_readings: int = 5


@dataclass(frozen=True)
class Reading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class CycleResult:
    action: str
    reason: str
    low_battery: bool
    next_sample_at: float


@dataclass(frozen=True)
class MonitorReport:
    cycles: list[dict[str, str | bool | float]]
    stored_readings: int
    average_temperature_celsius: float | None
    average_battery_volt: float | None
    privacy_note: str
    estimate_note: str


@dataclass
class FakeClock:
    now_seconds: float = 0.0

    def monotonic(self) -> float:
        return self.now_seconds

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("cannot move fake clock backward")
        self.now_seconds += seconds


@dataclass
class ReadingWindow:
    max_readings: int
    readings: deque[Reading] = field(init=False)

    def __post_init__(self) -> None:
        if self.max_readings <= 0:
            raise ValueError("max_readings must be positive")
        self.readings = deque(maxlen=self.max_readings)

    def add(self, reading: Reading) -> None:
        validate_reading(reading)
        self.readings.append(reading)

    def average(self, sensor_kind: str) -> float | None:
        values = [reading.value for reading in self.readings if reading.sensor_kind == sensor_kind]
        if not values:
            return None
        return sum(values) / len(values)


@dataclass
class SimulatedSensor:
    readings: list[Reading]
    index: int = 0

    def read_pair(self, sampled_at: float) -> list[Reading]:
        if self.index >= len(self.readings):
            return [
                Reading("temperature", 22.0, "celsius", sampled_at),
                Reading("battery", 3.8, "volt", sampled_at),
            ]
        pair = self.readings[self.index : self.index + 2]
        self.index += 2
        return [Reading(reading.sensor_kind, reading.value, reading.unit, sampled_at) for reading in pair]


def validate_config(config: MonitorConfig) -> None:
    if config.sample_interval_seconds < 5:
        raise ValueError("sample_interval_seconds must be at least 5 seconds")
    if config.low_power_multiplier < 1:
        raise ValueError("low_power_multiplier must be at least 1")
    if not 0.0 < config.low_battery_volt <= 5.5:
        raise ValueError("low_battery_volt must fit the simulated voltage range")
    if not 0 < config.work_window_seconds < config.sample_interval_seconds:
        raise ValueError("work_window_seconds must be shorter than the sampling interval")
    if not 1 <= config.max_recent_readings <= 50:
        raise ValueError("max_recent_readings must stay bounded")


def validate_reading(reading: Reading) -> None:
    if reading.sensor_kind == "temperature" and reading.unit == "celsius" and -40.0 <= reading.value <= 85.0:
        return
    if reading.sensor_kind == "battery" and reading.unit == "volt" and 0.0 <= reading.value <= 5.5:
        return
    raise ValueError("unsupported or out-of-range reading")


def effective_interval(config: MonitorConfig, low_battery: bool) -> float:
    validate_config(config)
    if low_battery:
        return config.sample_interval_seconds * config.low_power_multiplier
    return config.sample_interval_seconds


def run_monitor_cycle(
    *,
    now: float,
    last_sample_at: float,
    config: MonitorConfig,
    sensor: SimulatedSensor,
    window: ReadingWindow,
) -> CycleResult:
    validate_config(config)
    if now < last_sample_at:
        raise ValueError("clock moved backward")
    current_battery = window.average("battery")
    low_battery = current_battery is not None and current_battery <= config.low_battery_volt
    interval = effective_interval(config, low_battery)
    next_sample_at = last_sample_at + interval
    if now < next_sample_at:
        return CycleResult("rest", "not time to sample yet", low_battery, next_sample_at)
    for reading in sensor.read_pair(now):
        window.add(reading)
    sampled_battery = window.average("battery")
    low_battery_after = sampled_battery is not None and sampled_battery <= config.low_battery_volt
    return CycleResult("sample", "sampled simulated sensor pair", low_battery_after, now + effective_interval(config, low_battery_after))


def build_report(results: list[CycleResult], window: ReadingWindow) -> MonitorReport:
    return MonitorReport(
        cycles=[asdict(result) for result in results],
        stored_readings=len(window.readings),
        average_temperature_celsius=window.average("temperature"),
        average_battery_volt=window.average("battery"),
        privacy_note="Local simulation only; report uses no real device IDs, broker URLs, credentials, serial ports, or exact locations.",
        estimate_note="Duty-cycle behavior is simulated for software design; real battery life requires measurement on real hardware.",
    )


def write_report(report: MonitorReport, path: Path) -> Path:
    if path.is_absolute():
        raise ValueError("report path must be relative for this local demo")
    lower_path = str(path).lower()
    for banned in ["password", "secret", "token", "real-device", "home-address"]:
        if banned in lower_path:
            raise ValueError("report path contains sensitive-looking text")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return path


def demo(report_path: Path) -> Path:
    config = MonitorConfig()
    clock = FakeClock()
    window = ReadingWindow(config.max_recent_readings)
    sensor = SimulatedSensor(
        [
            Reading("temperature", 22.0, "celsius", 0.0),
            Reading("battery", 3.7, "volt", 0.0),
            Reading("temperature", 22.4, "celsius", 0.0),
            Reading("battery", 3.2, "volt", 0.0),
        ]
    )
    last_sample_at = 0.0
    results: list[CycleResult] = []
    for step in [30.0, 30.0, 90.0]:
        clock.advance(step)
        result = run_monitor_cycle(
            now=clock.monotonic(),
            last_sample_at=last_sample_at,
            config=config,
            sensor=sensor,
            window=window,
        )
        results.append(result)
        if result.action == "sample":
            last_sample_at = clock.monotonic()
    return write_report(build_report(results, window), report_path)


class LowDutyCycleMonitorTests(unittest.TestCase):
    def make_parts(self) -> tuple[MonitorConfig, ReadingWindow, SimulatedSensor]:
        config = MonitorConfig(sample_interval_seconds=10.0, low_power_multiplier=3.0, max_recent_readings=3)
        window = ReadingWindow(config.max_recent_readings)
        sensor = SimulatedSensor(
            [
                Reading("temperature", 21.0, "celsius", 0.0),
                Reading("battery", 3.6, "volt", 0.0),
                Reading("temperature", 21.5, "celsius", 0.0),
                Reading("battery", 3.1, "volt", 0.0),
            ]
        )
        return config, window, sensor

    def test_rests_before_interval(self) -> None:
        config, window, sensor = self.make_parts()
        result = run_monitor_cycle(now=5.0, last_sample_at=0.0, config=config, sensor=sensor, window=window)
        self.assertEqual(result.action, "rest")

    def test_samples_at_interval(self) -> None:
        config, window, sensor = self.make_parts()
        result = run_monitor_cycle(now=10.0, last_sample_at=0.0, config=config, sensor=sensor, window=window)
        self.assertEqual(result.action, "sample")
        self.assertEqual(len(window.readings), 2)

    def test_low_battery_extends_interval(self) -> None:
        config, window, sensor = self.make_parts()
        window.add(Reading("battery", 3.1, "volt", 0.0))
        result = run_monitor_cycle(now=20.0, last_sample_at=0.0, config=config, sensor=sensor, window=window)
        self.assertEqual(result.action, "rest")
        self.assertEqual(result.next_sample_at, 30.0)

    def test_window_stays_bounded(self) -> None:
        config, window, sensor = self.make_parts()
        run_monitor_cycle(now=10.0, last_sample_at=0.0, config=config, sensor=sensor, window=window)
        run_monitor_cycle(now=20.0, last_sample_at=10.0, config=config, sensor=sensor, window=window)
        self.assertLessEqual(len(window.readings), config.max_recent_readings)

    def test_invalid_config_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            validate_config(MonitorConfig(sample_interval_seconds=1.0))

    def test_report_is_privacy_safe(self) -> None:
        path = demo(Path(".verification-temp/iot-month08-capstone-tests/report.json"))
        text = path.read_text(encoding="utf-8").lower()
        self.assertIn("local simulation", text)
        self.assertNotIn("password", text)
        self.assertNotIn("mqtt://", text)
        self.assertNotIn("com", text)
        self.assertNotIn("room 101", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a simulated low-duty-cycle IoT monitor.")
    parser.add_argument("--test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--report", default=".verification-temp/iot-month08-capstone/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["low-duty-cycle-monitor"], exit=False)
        return

    path = demo(Path(args.report))
    print(f"Wrote low-duty-cycle monitor report to {path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Replacing the simulator with real hardware before timing, power, privacy, and safety reviews are complete.
- Writing a tight loop that samples continuously.
- Keeping unlimited readings because the first demo is small.
- Treating low-battery behavior as a log message instead of a behavior change.
- Including real device names, exact locations, broker URLs, credentials, or serial ports in reports.

## 💡 Reminder

A low-duty-cycle monitor should prove that rest, limits, validation, and reporting are part of the architecture.

## 🧼 Clean-Code Lens

- Keep configuration, timing, sampling, storage, and reporting separate.
- Keep the hardware boundary simulated by default.
- Use fake clocks for unit tests.
- Keep reports local, compact, and privacy-safe.

## 🧪 Practice Tasks

1. Add humidity readings with validation and summary output.
2. Add a report field for `sample_count`.
3. Add a command-line option for `--sample-interval-seconds` with validation.
4. Draft a deployment checklist covering real current measurement, sleep mode, sensor warm-up, network burst cost, local storage wear, credentials, and physical safety.

## ✅ Knowledge Check

1. Which class keeps recent readings bounded?
2. Why does low battery extend the effective sampling interval?
3. Why does the capstone use a fake clock in tests?
4. What does the privacy note intentionally omit?
5. What must happen before the simulator is replaced with real device code?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: ReadingWindow, low_power_multiplier, deterministic timing, private identifiers and secrets, deployment review
  WATCH: treating a simulated power pattern as hardware approval
END

PRACTICE
BEGIN
  CONSIDER: humidity range, report counter, argparse validation, measurement and safety checklist
  WATCH: adding live GPIO, network calls, credentials, or exact locations
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone treats rest as a first-class part of IoT design.
- Bounded memory, fake clocks, and conservative configuration make the monitor testable.
- Real power behavior still requires hardware measurement and deployment review.

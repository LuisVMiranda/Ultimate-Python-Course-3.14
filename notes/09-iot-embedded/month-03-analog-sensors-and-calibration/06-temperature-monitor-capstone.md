# Temperature Monitor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine ADC validation, conversion, calibration, smoothing, thresholds, reports, and tests.
- Build a simulated temperature monitor that runs without hardware.
- Write a privacy-aware local JSON report.
- Explain what must be reviewed before replacing the simulated reader with a real sensor.

## 🧠 Layman Explanation

This capstone is a safe training version of an environmental monitor. It reads simulated analog counts, converts them into temperature estimates, classifies the results, and writes a small report. Nothing talks to real hardware yet.

> Key mental model: a monitor should preserve raw evidence, explain corrections, and classify only values it can trust.

## 🌍 Why This Matters

Temperature monitoring appears in classrooms, labs, gardens, equipment rooms, small warehouses, and maker projects. A portfolio version should show more than "print a number." It should show validation, units, calibration, tests, safe file output, and honest limits.

| Capstone part | Professional habit |
|---|---|
| Simulated ADC reader | Hardware boundary is replaceable |
| Raw count validation | Impossible data is stopped early |
| Conversion | Units and formulas are visible |
| Calibration | Corrections are documented |
| Smoothing | Noise is reduced carefully |
| Tests | Rules run without a board |
| Report | Local artifacts avoid private paths |

## 📚 Concept Walkthrough

Read the capstone in layers:

1. Data classes describe raw samples, calibration, thresholds, and monitor records.
2. A simulated reader supplies repeatable ADC counts.
3. Conversion turns counts into voltage and Celsius.
4. Calibration and smoothing refine valid readings.
5. Classification separates valid alerts from invalid data.
6. Tests prove the rules without hardware.
7. The demo writes a local JSON report with no absolute paths.

## 💻 Code Example

```python
import argparse
import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import fmean


@dataclass(frozen=True)
class RawAnalogSample:
    sample: int
    sensor_name: str
    raw_count: int
    adc_bits: int = 10
    reference_voltage: float = 3.3


@dataclass(frozen=True)
class Calibration:
    offset_celsius: float = 0.0
    scale: float = 1.0


@dataclass(frozen=True)
class TemperatureThresholds:
    cold_celsius: float = 5.0
    hot_celsius: float = 30.0
    valid_min_celsius: float = -40.0
    valid_max_celsius: float = 85.0


@dataclass(frozen=True)
class MonitorRecord:
    sample: int
    sensor_name: str
    raw_count: int
    voltage: float | None
    raw_celsius: float | None
    corrected_celsius: float | None
    smoothed_celsius: float | None
    status: str


class SimulatedAnalogReader:
    def __init__(self, sensor_name: str, counts: list[int]) -> None:
        if not sensor_name:
            raise ValueError("sensor_name is required")
        if not counts:
            raise ValueError("counts cannot be empty")
        self.sensor_name = sensor_name
        self._counts = counts
        self._index = 0

    def read(self, sample: int) -> RawAnalogSample:
        raw_count = self._counts[self._index % len(self._counts)]
        self._index += 1
        return RawAnalogSample(sample=sample, sensor_name=self.sensor_name, raw_count=raw_count)


class RollingAverage:
    def __init__(self, window_size: int) -> None:
        if window_size < 1:
            raise ValueError("window_size must be at least 1")
        self.window_size = window_size
        self._values: list[float] = []

    def add(self, value: float) -> float:
        self._values.append(value)
        self._values = self._values[-self.window_size :]
        return round(fmean(self._values), 2)


def adc_max_count(adc_bits: int) -> int:
    if adc_bits < 1:
        raise ValueError("adc_bits must be positive")
    return (2**adc_bits) - 1


def count_to_voltage(sample: RawAnalogSample) -> float:
    maximum = adc_max_count(sample.adc_bits)
    if not 0 <= sample.raw_count <= maximum:
        raise ValueError("raw_count is outside the ADC range")
    if sample.reference_voltage <= 0:
        raise ValueError("reference_voltage must be positive")
    return round((sample.raw_count / maximum) * sample.reference_voltage, 4)


def voltage_to_celsius(voltage: float) -> float:
    if voltage < 0:
        raise ValueError("voltage cannot be negative")
    return round((voltage - 0.5) / 0.01, 2)


def apply_calibration(celsius: float, calibration: Calibration) -> float:
    if calibration.scale <= 0:
        raise ValueError("calibration scale must be positive")
    return round((celsius * calibration.scale) + calibration.offset_celsius, 2)


def classify_temperature(celsius: float, thresholds: TemperatureThresholds) -> str:
    if thresholds.valid_min_celsius >= thresholds.valid_max_celsius:
        raise ValueError("valid thresholds are inverted")
    if not thresholds.valid_min_celsius <= thresholds.cold_celsius < thresholds.hot_celsius <= thresholds.valid_max_celsius:
        raise ValueError("alert thresholds must fit inside the valid range")
    if celsius < thresholds.valid_min_celsius or celsius > thresholds.valid_max_celsius:
        return "invalid"
    if celsius <= thresholds.cold_celsius:
        return "cold-alert"
    if celsius >= thresholds.hot_celsius:
        return "hot-alert"
    return "ok"


def build_record(
    sample: RawAnalogSample,
    smoother: RollingAverage,
    calibration: Calibration,
    thresholds: TemperatureThresholds,
) -> MonitorRecord:
    try:
        voltage = count_to_voltage(sample)
        raw_celsius = voltage_to_celsius(voltage)
        corrected = apply_calibration(raw_celsius, calibration)
        status = classify_temperature(corrected, thresholds)
        smoothed = None if status == "invalid" else smoother.add(corrected)
    except ValueError:
        return MonitorRecord(sample.sample, sample.sensor_name, sample.raw_count, None, None, None, None, "invalid")

    return MonitorRecord(
        sample=sample.sample,
        sensor_name=sample.sensor_name,
        raw_count=sample.raw_count,
        voltage=voltage,
        raw_celsius=raw_celsius,
        corrected_celsius=corrected,
        smoothed_celsius=smoothed,
        status=status,
    )


def collect_monitor_records(reader: SimulatedAnalogReader, sample_count: int) -> list[MonitorRecord]:
    if sample_count < 1:
        raise ValueError("sample_count must be at least 1")
    smoother = RollingAverage(window_size=3)
    calibration = Calibration(offset_celsius=-1.0, scale=1.01)
    thresholds = TemperatureThresholds()
    return [build_record(reader.read(sample), smoother, calibration, thresholds) for sample in range(1, sample_count + 1)]


def safe_output_dir(root: Path, folder_name: str = "iot-month03-temperature-monitor") -> Path:
    if not folder_name or "/" in folder_name or "\\" in folder_name:
        raise ValueError("folder_name must be a simple local folder name")
    output = root / folder_name
    output.mkdir(parents=True, exist_ok=True)
    return output


def write_report(output_dir: Path, records: list[MonitorRecord]) -> Path:
    report = {
        "project": "simulated temperature monitor",
        "record_count": len(records),
        "statuses": sorted({record.status for record in records}),
        "records": [asdict(record) for record in records],
        "absolute_paths_included": False,
        "hardware_required": False,
    }
    path = output_dir / "report.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return path


def run_demo(output_root: Path, sample_count: int) -> Path:
    reader = SimulatedAnalogReader("sim-temp-analog-01", [155, 217, 279, 1024, 124])
    records = collect_monitor_records(reader, sample_count)
    output_dir = safe_output_dir(output_root)
    return write_report(output_dir, records)


class TemperatureMonitorTests(unittest.TestCase):
    def test_adc_range_rejects_too_large_count(self) -> None:
        sample = RawAnalogSample(1, "sim-temp", 1024)
        with self.assertRaises(ValueError):
            count_to_voltage(sample)

    def test_known_voltage_to_celsius(self) -> None:
        self.assertEqual(voltage_to_celsius(0.75), 25.0)

    def test_invalid_record_does_not_enter_smoother(self) -> None:
        smoother = RollingAverage(3)
        record = build_record(
            RawAnalogSample(1, "sim-temp", 1024),
            smoother,
            Calibration(),
            TemperatureThresholds(),
        )
        self.assertEqual(record.status, "invalid")
        self.assertIsNone(record.smoothed_celsius)

    def test_collection_contains_expected_statuses(self) -> None:
        reader = SimulatedAnalogReader("sim-temp", [155, 217, 279, 1024])
        records = collect_monitor_records(reader, 4)
        self.assertIn("invalid", {record.status for record in records})
        self.assertEqual(records[0].sensor_name, "sim-temp")

    def test_report_omits_absolute_paths(self) -> None:
        report_path = run_demo(Path("."), 3)
        text = report_path.read_text(encoding="utf-8")
        self.assertIn('"absolute_paths_included": false', text)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a simulated analog temperature monitor.")
    parser.add_argument("--samples", type=int, default=5, help="number of simulated readings to collect")
    parser.add_argument("--output-root", type=Path, default=Path("."), help="local folder that receives the report")
    parser.add_argument("--test", action="store_true", help="run deterministic tests instead of the demo")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        unittest.main(argv=["temperature_monitor_tests"], exit=False)
        return
    report = run_demo(args.output_root, args.samples)
    print(f"wrote temperature monitor report to {report.parent.name}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating a simulated monitor as proof that physical wiring is safe.
- Classifying an impossible raw count as a real hot or cold condition.
- Hiding raw counts after calibration.
- Writing reports with absolute paths, exact room names, or real device identifiers.
- Letting file-writing code spread through conversion and classification functions.

## 💡 Reminder

The capstone proves the software contract. A real sensor still needs board documentation, voltage checks, pin review, calibration evidence, and supervised first runs.

## 🧼 Clean-Code Lens

- Keep raw samples immutable.
- Keep conversion, calibration, smoothing, classification, and reporting separate.
- Use fake sample lists for deterministic tests.
- Write artifacts under one controlled local output folder.
- Keep reports privacy-aware and clear about hardware not being required.

## 🧪 Practice Tasks

1. Add a `--window-size` CLI option for the rolling average.
2. Add a humidity monitor by reusing the same validation shape.
3. Add a test that verifies invalid readings do not change the rolling average.
4. Add a report field with counts per status but no output path.
5. Write a hardware-readiness checklist for replacing `SimulatedAnalogReader`.

## ✅ Knowledge Check

1. Which part of the capstone is the future hardware boundary?
2. Why does the capstone preserve raw counts?
3. Why is smoothing skipped for invalid readings?
4. What privacy rule does the JSON report follow?
5. What must be reviewed before connecting a real analog sensor?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: SimulatedAnalogReader today, real adapter later
END

CHECK 2
BEGIN
  CONSIDER: evidence, debugging, calibration review
END

CHECK 3
BEGIN
  CONSIDER: do not let impossible data affect estimates
END

CHECK 4
BEGIN
  CONSIDER: no absolute paths, no real identifiers
END

CHECK 5
BEGIN
  CONSIDER: board docs, voltage, ADC resolution, wiring, calibration
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: statistics](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [MicroPython documentation: ADC](https://docs.micropython.org/en/latest/library/machine.ADC.html)
- [CircuitPython documentation](https://docs.circuitpython.org/)

## 🧭 Takeaways

- A useful temperature monitor separates evidence, estimates, and decisions.
- Calibration and smoothing improve readings only when validation happens first.
- Real hardware should be added through a reviewed adapter after software behavior is tested.


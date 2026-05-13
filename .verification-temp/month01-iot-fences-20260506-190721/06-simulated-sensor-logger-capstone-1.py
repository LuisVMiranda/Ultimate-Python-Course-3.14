import argparse
import csv
import json
import unittest
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from time import sleep, time


@dataclass(frozen=True)
class RawReading:
    sample: int
    sensor_id: str
    kind: str
    value: float
    unit: str
    timestamp: float


@dataclass(frozen=True)
class LoggedReading:
    sample: int
    sensor_id: str
    kind: str
    raw_value: float
    corrected_value: float
    unit: str
    status: str
    alert: str
    timestamp: float


class SimulatedEnvironmentSensor:
    def __init__(self, sensor_id: str, values: list[float]) -> None:
        if not values:
            raise ValueError("values cannot be empty")
        self.sensor_id = sensor_id
        self._values = values
        self._index = 0

    def read_temperature(self, sample: int) -> RawReading:
        value = self._values[self._index % len(self._values)]
        self._index += 1
        return RawReading(
            sample=sample,
            sensor_id=self.sensor_id,
            kind="temperature",
            value=value,
            unit="C",
            timestamp=round(time(), 3),
        )


def validate_temperature(reading: RawReading, offset: float = 0.0) -> LoggedReading:
    corrected = round(reading.value + offset, 2)
    if reading.unit != "C":
        status = "unsupported-unit"
    elif reading.value < -40 or reading.value > 85:
        status = "raw-out-of-range"
    elif corrected < -40 or corrected > 85:
        status = "corrected-out-of-range"
    else:
        status = "ok"

    if status != "ok":
        alert = "ignore-invalid-reading"
    elif corrected >= 30:
        alert = "hot-alert"
    elif corrected <= 5:
        alert = "cold-alert"
    else:
        alert = "none"

    return LoggedReading(
        sample=reading.sample,
        sensor_id=reading.sensor_id,
        kind=reading.kind,
        raw_value=reading.value,
        corrected_value=corrected,
        unit=reading.unit,
        status=status,
        alert=alert,
        timestamp=reading.timestamp,
    )


def collect_readings(
    read_one: Callable[[int], RawReading],
    sample_count: int,
    delay_seconds: float,
    sleeper: Callable[[float], None] = sleep,
) -> list[LoggedReading]:
    if sample_count < 1:
        raise ValueError("sample_count must be at least 1")
    if delay_seconds < 0:
        raise ValueError("delay_seconds cannot be negative")

    records: list[LoggedReading] = []
    for sample in range(1, sample_count + 1):
        records.append(validate_temperature(read_one(sample), offset=-0.5))
        if sample < sample_count:
            sleeper(delay_seconds)
    return records


def safe_output_dir(root: Path, folder_name: str = "iot-month01-output") -> Path:
    if not folder_name or "/" in folder_name or "\\" in folder_name:
        raise ValueError("folder_name must be a simple local folder name")
    output = root / folder_name
    output.mkdir(parents=True, exist_ok=True)
    return output


def write_csv(path: Path, records: list[LoggedReading]) -> None:
    if not records:
        raise ValueError("records cannot be empty")
    rows = [asdict(record) for record in records]
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(path: Path, records: list[LoggedReading]) -> None:
    if not records:
        raise ValueError("records cannot be empty")
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(asdict(record), sort_keys=True) + "\n")


def write_privacy_report(path: Path, records: list[LoggedReading]) -> None:
    report = {
        "project": "simulated sensor logger",
        "record_count": len(records),
        "alerts": sorted({record.alert for record in records if record.alert != "none"}),
        "absolute_paths_included": False,
    }
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


class SensorLoggerTests(unittest.TestCase):
    def test_validation_names_invalid_and_alerts(self) -> None:
        hot = validate_temperature(RawReading(1, "sim-temp-01", "temperature", 31.0, "C", 1.0))
        invalid = validate_temperature(RawReading(2, "sim-temp-01", "temperature", 100.0, "C", 2.0))
        self.assertEqual(hot.alert, "hot-alert")
        self.assertEqual(invalid.status, "raw-out-of-range")
        self.assertEqual(invalid.alert, "ignore-invalid-reading")

    def test_collection_uses_fake_sleeper(self) -> None:
        sensor = SimulatedEnvironmentSensor("sim-temp-01", [22.0, 31.0, 4.0])
        delays: list[float] = []
        records = collect_readings(sensor.read_temperature, 3, 0.25, sleeper=delays.append)
        self.assertEqual([record.alert for record in records], ["none", "hot-alert", "cold-alert"])
        self.assertEqual(delays, [0.25, 0.25])

    def test_output_folder_rejects_nested_names(self) -> None:
        with self.assertRaises(ValueError):
            safe_output_dir(Path("."), "../private")


def run_demo(root: Path, samples: int, delay: float) -> Path:
    sensor = SimulatedEnvironmentSensor("sim-temp-01", [22.4, 31.2, 4.8, 86.0])
    records = collect_readings(sensor.read_temperature, samples, delay)
    output = safe_output_dir(root)
    write_csv(output / "readings.csv", records)
    write_jsonl(output / "readings.jsonl", records)
    write_privacy_report(output / "privacy-report.json", records)
    return output


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a simulated IoT sensor logger.")
    parser.add_argument("--samples", type=int, default=4, help="number of samples to collect")
    parser.add_argument("--delay", type=float, default=0.0, help="seconds to wait between samples")
    parser.add_argument("--output-root", type=Path, default=Path("."), help="local folder that receives output")
    parser.add_argument("--test", action="store_true", help="run deterministic tests instead of the demo")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        unittest.main(argv=["sensor_logger_tests"], exit=False)
        return
    output = run_demo(args.output_root, args.samples, args.delay)
    print(f"wrote simulated sensor logs to {output.name}")


if __name__ == "__main__":
    main()

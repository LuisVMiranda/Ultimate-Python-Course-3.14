import argparse
import json
import unittest
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str


@dataclass(frozen=True)
class BufferRecord:
    idempotency_key: str
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str
    attempts: int = 0
    schema_version: int = 1


@dataclass(frozen=True)
class ReplayReport:
    sent_count: int
    buffered_count: int
    dropped_count: int
    duplicate_count: int
    rejection_reasons: list[str]
    privacy_note: str


@dataclass
class FakeNetworkClient:
    available: bool
    failures_before_success: int = 0
    accepted_keys: set[str] = field(default_factory=set)

    def send(self, record: BufferRecord) -> str:
        if not self.available:
            return "unavailable"
        if self.failures_before_success > 0:
            self.failures_before_success -= 1
            return "temporary-failure"
        if record.idempotency_key in self.accepted_keys:
            return "duplicate"
        self.accepted_keys.add(record.idempotency_key)
        return "sent"


class JsonLinesBuffer:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, record: BufferRecord) -> None:
        validate_record(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(asdict(record), sort_keys=True) + "\n")

    def load(self) -> list[BufferRecord]:
        if not self.path.exists():
            return []
        records: list[BufferRecord] = []
        with self.path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue
                try:
                    record = BufferRecord(**json.loads(line))
                    validate_record(record)
                except (TypeError, ValueError, json.JSONDecodeError) as exc:
                    raise ValueError(f"invalid buffer line {line_number}: {exc}") from exc
                records.append(record)
        return records

    def replace(self, records: list[BufferRecord]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            for record in records:
                validate_record(record)
                file.write(json.dumps(asdict(record), sort_keys=True) + "\n")


def validate_record(record: BufferRecord) -> None:
    if record.schema_version != 1:
        raise ValueError("unsupported schema version")
    if not record.idempotency_key.startswith("demo-"):
        raise ValueError("idempotency key must use a privacy-safe demo prefix")
    if not record.sampled_at.endswith("Z"):
        raise ValueError("timestamp should be an explicit UTC-style demo value")
    if record.sensor_kind == "temperature" and record.unit == "celsius" and -40.0 <= record.value <= 85.0:
        return
    if record.sensor_kind == "humidity" and record.unit == "percent" and 0.0 <= record.value <= 100.0:
        return
    if record.sensor_kind == "battery" and record.unit == "volt" and 0.0 <= record.value <= 5.5:
        return
    raise ValueError("unsupported or out-of-range reading")


def make_record(reading: SensorReading, sequence: int) -> BufferRecord:
    key_kind = reading.sensor_kind.replace("_", "-")
    return BufferRecord(
        idempotency_key=f"demo-{key_kind}-{sequence:04d}",
        sensor_kind=reading.sensor_kind,
        value=reading.value,
        unit=reading.unit,
        sampled_at=reading.sampled_at,
    )


def collect_readings(
    readings: list[SensorReading],
    buffer: JsonLinesBuffer,
    network: FakeNetworkClient,
    *,
    max_buffer_records: int,
) -> ReplayReport:
    sent = 0
    buffered = 0
    dropped = 0
    duplicates = 0
    reasons: list[str] = []

    for index, reading in enumerate(readings, start=1):
        try:
            record = make_record(reading, index)
            validate_record(record)
        except ValueError as exc:
            dropped += 1
            reasons.append(str(exc))
            continue

        result = network.send(record)
        if result == "sent":
            sent += 1
        elif result == "duplicate":
            duplicates += 1
        else:
            if len(buffer.load()) >= max_buffer_records:
                dropped += 1
                reasons.append("offline buffer is full")
                continue
            buffer.append(record)
            buffered += 1

    return ReplayReport(
        sent,
        buffered,
        dropped,
        duplicates,
        reasons,
        "Local simulation only; report omits real device IDs, broker URLs, credentials, and exact locations.",
    )


def replay_buffer(buffer: JsonLinesBuffer, network: FakeNetworkClient, *, max_attempts: int) -> ReplayReport:
    sent = 0
    duplicates = 0
    dropped = 0
    reasons: list[str] = []
    remaining: list[BufferRecord] = []

    for record in buffer.load():
        result = network.send(record)
        if result == "sent":
            sent += 1
            continue
        if result == "duplicate":
            duplicates += 1
            continue

        attempts = record.attempts + 1
        if attempts >= max_attempts:
            dropped += 1
            reasons.append(f"{record.idempotency_key} exceeded retry limit")
            continue
        remaining.append(
            BufferRecord(
                record.idempotency_key,
                record.sensor_kind,
                record.value,
                record.unit,
                record.sampled_at,
                attempts,
                record.schema_version,
            )
        )

    buffer.replace(remaining)
    return ReplayReport(
        sent,
        len(remaining),
        dropped,
        duplicates,
        reasons,
        "Local simulation only; report omits real device IDs, broker URLs, credentials, and exact locations.",
    )


def write_report(report: ReplayReport, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return path


def demo(buffer_path: Path, report_path: Path) -> Path:
    buffer = JsonLinesBuffer(buffer_path)
    buffer.replace([])
    readings = [
        SensorReading("temperature", 22.6, "celsius", "2026-05-07T12:00:00Z"),
        SensorReading("humidity", 49.5, "percent", "2026-05-07T12:00:05Z"),
        SensorReading("battery", 3.7, "volt", "2026-05-07T12:00:10Z"),
        SensorReading("temperature", 120.0, "celsius", "2026-05-07T12:00:15Z"),
    ]
    collect_readings(readings, buffer, FakeNetworkClient(available=False), max_buffer_records=5)
    replay_report = replay_buffer(buffer, FakeNetworkClient(available=True, failures_before_success=1), max_attempts=3)
    return write_report(replay_report, report_path)


class NetworkResilientLoggerTests(unittest.TestCase):
    def setUp(self) -> None:
        base = Path(".verification-temp/iot-month06-capstone-tests")
        base.mkdir(parents=True, exist_ok=True)
        self.buffer = JsonLinesBuffer(base / "pending.jsonl")
        self.buffer.replace([])

    def test_buffers_when_network_is_unavailable(self) -> None:
        report = collect_readings(
            [SensorReading("temperature", 21.5, "celsius", "2026-05-07T12:00:00Z")],
            self.buffer,
            FakeNetworkClient(available=False),
            max_buffer_records=3,
        )
        self.assertEqual(report.buffered_count, 1)
        self.assertEqual(len(self.buffer.load()), 1)

    def test_rejects_invalid_reading(self) -> None:
        report = collect_readings(
            [SensorReading("humidity", 150.0, "percent", "2026-05-07T12:00:00Z")],
            self.buffer,
            FakeNetworkClient(available=True),
            max_buffer_records=3,
        )
        self.assertEqual(report.dropped_count, 1)
        self.assertEqual(self.buffer.load(), [])

    def test_replays_after_recovery(self) -> None:
        collect_readings(
            [SensorReading("battery", 3.8, "volt", "2026-05-07T12:00:00Z")],
            self.buffer,
            FakeNetworkClient(available=False),
            max_buffer_records=3,
        )
        report = replay_buffer(self.buffer, FakeNetworkClient(available=True), max_attempts=3)
        self.assertEqual(report.sent_count, 1)
        self.assertEqual(self.buffer.load(), [])

    def test_duplicate_replay_clears_pending_record(self) -> None:
        self.buffer.append(BufferRecord("demo-temperature-0001", "temperature", 20.0, "celsius", "2026-05-07T12:00:00Z"))
        report = replay_buffer(
            self.buffer,
            FakeNetworkClient(available=True, accepted_keys={"demo-temperature-0001"}),
            max_attempts=3,
        )
        self.assertEqual(report.duplicate_count, 1)
        self.assertEqual(self.buffer.load(), [])

    def test_report_is_privacy_safe(self) -> None:
        path = write_report(
            ReplayReport(1, 0, 0, 0, [], "Local simulation only; report omits real device IDs, broker URLs, credentials, and exact locations."),
            Path(".verification-temp/iot-month06-capstone-tests/report.json"),
        )
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("password", text.lower())
        self.assertNotIn("mqtt://", text.lower())
        self.assertNotIn("serial", text.lower())


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a simulated network-resilient IoT logger.")
    parser.add_argument("--test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--buffer", default=".verification-temp/iot-month06-capstone/pending.jsonl")
    parser.add_argument("--report", default=".verification-temp/iot-month06-capstone/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["network-resilient-logger"], exit=False)
        return

    report_path = demo(Path(args.buffer), Path(args.report))
    print(f"Wrote network-resilient logger report to {report_path}")


if __name__ == "__main__":
    main()

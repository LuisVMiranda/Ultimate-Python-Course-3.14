import argparse
import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class FakeSerialStream:
    chunks: list[bytes]

    def read(self, size: int) -> bytes:
        if size < 1:
            raise ValueError("size must be positive")
        if not self.chunks:
            return b""
        chunk = self.chunks.pop(0)
        head = chunk[:size]
        tail = chunk[size:]
        if tail:
            self.chunks.insert(0, tail)
        return head


@dataclass(frozen=True)
class Telemetry:
    temperature_c: float
    humidity_percent: float
    status: str


@dataclass(frozen=True)
class ReaderResult:
    accepted: list[Telemetry]
    rejected: list[str]
    timeouts: int


def checksum(payload: str) -> int:
    return sum(payload.encode("utf-8")) % 256


def build_line(payload: str) -> bytes:
    return f"{payload},SUM={checksum(payload)}\n".encode("utf-8")


def collect_lines(stream: FakeSerialStream, *, max_reads: int, max_buffer_bytes: int) -> tuple[list[bytes], int]:
    buffer = b""
    lines: list[bytes] = []
    timeouts = 0

    for _ in range(max_reads):
        chunk = stream.read(24)
        if not chunk:
            timeouts += 1
            continue

        buffer += chunk
        if len(buffer) > max_buffer_bytes:
            raise ValueError("serial buffer exceeded safe limit")

        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if line.strip():
                lines.append(line.strip())

    return lines, timeouts


def parse_fields(payload: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for part in payload.split(","):
        key, separator, value = part.partition("=")
        if separator != "=":
            raise ValueError(f"bad field: {part!r}")
        key = key.strip().upper()
        if key in fields:
            raise ValueError(f"duplicate field: {key}")
        fields[key] = value.strip()
    return fields


def validate_line(raw_line: bytes) -> Telemetry:
    try:
        line = raw_line.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError("invalid UTF-8") from exc

    payload, separator, checksum_text = line.rpartition(",SUM=")
    if separator != ",SUM=":
        raise ValueError("missing checksum")
    if checksum(payload) != int(checksum_text):
        raise ValueError("checksum mismatch")

    fields = parse_fields(payload)
    missing = {"TEMP", "HUM", "STATUS"} - fields.keys()
    if missing:
        raise ValueError(f"missing fields: {sorted(missing)}")

    temperature = float(fields["TEMP"])
    humidity = float(fields["HUM"])
    status = fields["STATUS"].upper()

    if not -40.0 <= temperature <= 85.0:
        raise ValueError("temperature outside expected range")
    if not 0.0 <= humidity <= 100.0:
        raise ValueError("humidity outside expected range")
    if status not in {"OK", "WARN", "ERROR"}:
        raise ValueError("unknown status")

    return Telemetry(temperature_c=temperature, humidity_percent=humidity, status=status)


def read_device_data(stream: FakeSerialStream) -> ReaderResult:
    accepted: list[Telemetry] = []
    rejected: list[str] = []
    lines, timeouts = collect_lines(stream, max_reads=10, max_buffer_bytes=200)

    for raw_line in lines:
        try:
            accepted.append(validate_line(raw_line))
        except (ValueError, UnicodeDecodeError) as exc:
            rejected.append(str(exc))

    return ReaderResult(accepted=accepted, rejected=rejected, timeouts=timeouts)


def write_report(result: ReaderResult, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "accepted_count": len(result.accepted),
        "rejected_count": len(result.rejected),
        "timeouts": result.timeouts,
        "accepted": [asdict(item) for item in result.accepted],
        "rejection_reasons": result.rejected,
        "privacy_note": "Simulated data only; no real port, username, or device identifier recorded.",
    }
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return output_path


def demo(output_path: Path) -> Path:
    good_payload = "TEMP=22.4,HUM=44.0,STATUS=OK"
    warn_payload = "TEMP=31.0,HUM=50.0,STATUS=WARN"
    chunks = [
        build_line(good_payload)[:12],
        build_line(good_payload)[12:],
        b"TEMP=22.4,HUM=44.0,STATUS=OK,SUM=0\n",
        build_line(warn_payload),
        b"",
    ]
    result = read_device_data(FakeSerialStream(chunks))
    return write_report(result, output_path)


class DeviceDataReaderTests(unittest.TestCase):
    def test_accepts_valid_line(self) -> None:
        payload = "TEMP=20.0,HUM=40.0,STATUS=OK"
        telemetry = validate_line(build_line(payload).strip())
        self.assertEqual(telemetry.status, "OK")

    def test_rejects_bad_checksum(self) -> None:
        with self.assertRaises(ValueError):
            validate_line(b"TEMP=20.0,HUM=40.0,STATUS=OK,SUM=0")

    def test_reader_counts_timeout(self) -> None:
        result = read_device_data(FakeSerialStream([b""]))
        self.assertEqual(result.timeouts, 10)

    def test_report_avoids_port_names(self) -> None:
        result = ReaderResult(accepted=[], rejected=["bad data"], timeouts=1)
        path = write_report(result, Path(".verification-temp/iot-month04-demo/report.json"))
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("COM", text)
        self.assertNotIn("/dev/", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the simulated device data reader.")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    parser.add_argument("--output", default=".verification-temp/iot-month04-demo/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["device-data-reader"], exit=False)
        return

    report_path = demo(Path(args.output))
    print(f"Wrote simulated report to {report_path}")


if __name__ == "__main__":
    main()
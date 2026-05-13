# Device Data Reader Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine serial framing, decoding, parsing, validation, checksums, reports, and tests.
- Build a simulated device data reader that runs without hardware.
- Write a privacy-aware local JSON report.
- Explain what must change before connecting to a real serial port.

## 🧠 Layman Explanation

This capstone is a safe practice version of a device monitor. It reads fake serial bytes, rebuilds lines, checks whether messages make sense, and writes a small report. The hardware boundary is simulated so the software can be practiced and tested first.

> Key mental model: a device reader should trust a message only after framing, decoding, parsing, checksum verification, and range validation.

## 🌍 Why This Matters

A portfolio-quality IoT reader should show more than "print whatever the device sends." Employers and collaborators want to see clear boundaries, safe defaults, useful tests, privacy-aware reports, and honest statements about simulation limits.

| Capstone part | Professional habit |
|---|---|
| Fake serial reader | Hardware boundary is replaceable |
| Bounded line collection | The loop cannot wait forever |
| Strict decoding | Bad bytes are visible |
| Validation | Bad data is rejected before reporting |
| Tests | Rules run without a board |
| Privacy report | Local artifact avoids real port details |

## 📚 Concept Walkthrough

The capstone has seven layers:

1. A fake serial stream returns byte chunks.
2. A bounded collector rebuilds newline-framed messages.
3. A decoder turns bytes into text.
4. A parser turns text into fields.
5. A validator checks checksum, required fields, ranges, and status.
6. A report writer saves only safe summary data.
7. Tests prove good messages, bad checksums, and timeout behavior.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Connecting a real device before the parser and validator have tests.
- Including real port names, hostnames, usernames, or device serial numbers in public reports.
- Trusting a checksum as proof that the device is authorized.
- Letting malformed messages crash the entire reader.

## 💡 Reminder

The simulated reader is a software rehearsal. Real hardware still needs wiring checks, permission checks, baud-rate matching, and safe operating procedures.

## 🧼 Clean-Code Lens

- Keep the fake stream and future real stream behind the same small `read(size)` boundary.
- Keep report writing separate from validation.
- Store rejection reasons, not raw private device identifiers.
- Make test mode explicit and default the example to local simulated data.

## 🧪 Practice Tasks

1. Add a `BATTERY` field with range validation.
2. Add a `--max-reads` command-line option with a safe upper limit.
3. Replace rejection strings with structured error records.
4. Draft a short README section explaining what real-hardware checks remain.

## ✅ Knowledge Check

1. Which capstone layer creates complete serial messages from chunks?
2. Why does `validate_line()` decode before parsing fields?
3. What does the checksum protect against, and what does it not prove?
4. Why does the report include counts and reasons instead of real port names?
5. What should be reviewed before replacing `FakeSerialStream` with pySerial?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: collect_lines, strict decode, corruption not authorization, privacy
  WATCH: skipping hardware safety review
END

PRACTICE
BEGIN
  CONSIDER: numeric range, argparse validation, error dataclass, README limits
  WATCH: exposing real device identifiers
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [pySerial official documentation](https://pyserial.readthedocs.io/)

## 🧭 Takeaways

- A professional serial reader separates collection, decoding, parsing, validation, reporting, and tests.
- Privacy-safe reports are part of device-adjacent engineering.
- Simulation is the right first step, not the final hardware sign-off.

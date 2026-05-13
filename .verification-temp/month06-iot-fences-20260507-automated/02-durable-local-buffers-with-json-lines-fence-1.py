import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class BufferRecord:
    idempotency_key: str
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str
    schema_version: int = 1


def validate_record(record: BufferRecord) -> None:
    if record.schema_version != 1:
        raise ValueError("unsupported buffer schema")
    if not record.idempotency_key.startswith("demo-"):
        raise ValueError("idempotency key should use a privacy-safe demo prefix")
    if record.sensor_kind == "temperature" and record.unit == "celsius":
        if -40.0 <= record.value <= 85.0:
            return
    if record.sensor_kind == "humidity" and record.unit == "percent":
        if 0.0 <= record.value <= 100.0:
            return
    raise ValueError("unsupported or out-of-range record")


class JsonLinesBuffer:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, record: BufferRecord) -> None:
        validate_record(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(asdict(record), sort_keys=True)
        with self.path.open("a", encoding="utf-8") as buffer_file:
            buffer_file.write(line + "\n")

    def load_all(self) -> list[BufferRecord]:
        if not self.path.exists():
            return []
        records: list[BufferRecord] = []
        with self.path.open("r", encoding="utf-8") as buffer_file:
            for line_number, line in enumerate(buffer_file, start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    data = json.loads(stripped)
                    record = BufferRecord(**data)
                    validate_record(record)
                except (TypeError, ValueError, json.JSONDecodeError) as exc:
                    raise ValueError(f"invalid buffer line {line_number}: {exc}") from exc
                records.append(record)
        return records


def demo() -> None:
    buffer = JsonLinesBuffer(Path(".verification-temp/iot-month06-jsonl/pending.jsonl"))
    buffer.append(BufferRecord("demo-001", "temperature", 22.7, "celsius", "2026-05-07T12:00:00Z"))
    buffer.append(BufferRecord("demo-002", "humidity", 47.5, "percent", "2026-05-07T12:00:05Z"))

    for record in buffer.load_all():
        print(f"{record.idempotency_key}: {record.sensor_kind}={record.value} {record.unit}")


if __name__ == "__main__":
    demo()

# Durable Local Buffers With JSON Lines

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why memory-only buffers are not enough for many devices.
- Store buffered readings as JSON Lines records.
- Load pending records back from a local file.
- Keep buffer files readable, versioned, and privacy-aware.

## 🧠 Layman Explanation

A memory-only list is like writing notes on a whiteboard. It is useful while the device is running, but the notes disappear if the process restarts. A small local file is more like a notebook: still not permanent forever, but much more useful after a reboot.

> Key mental model: durable buffering means the device can restart without pretending unsent readings never existed.

## 🌍 Why This Matters

Edge devices can lose power, restart during updates, or be unplugged by mistake. If unsent readings live only in a Python list, the outage erases them. A durable buffer keeps a simple, inspectable record of pending work.

| Format | Strength | Risk |
|---|---|---|
| Python list | Simple while running | Lost on restart |
| One big JSON array | Easy to parse | Harder to append safely |
| JSON Lines | Easy to append one record at a time | Needs one valid JSON object per line |
| SQLite | Stronger querying and transactions | More concepts for a first offline buffer |

## 📚 Concept Walkthrough

JSON Lines means each line is a complete JSON object. That makes append-style buffers straightforward:

1. Validate a reading.
2. Convert it to a small dictionary.
3. Write one JSON object plus a newline.
4. Later, read each line and parse it independently.

The file should not contain secrets, real serial numbers, exact private locations, or credentials. Beginner examples should use simulated site and zone labels.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Writing Python `repr()` strings instead of JSON.
- Appending invalid readings because "the buffer is only temporary."
- Using real device serial numbers as idempotency keys.
- Treating a corrupt line as harmless without surfacing it.
- Forgetting `encoding="utf-8"` when reading and writing text files.

## 💡 Reminder

The buffer is part of the system, so validate data before it enters the file and again when it leaves.

## 🧼 Clean-Code Lens

- Put file access behind a small class.
- Keep records versioned with `schema_version`.
- Prefer one appendable record per line for beginner-friendly durability.
- Raise clear errors when stored records are corrupt.

## 🧪 Practice Tasks

1. Add a battery record type with volt validation.
2. Add a `count()` method that returns the number of valid pending records.
3. Create a corrupt line manually and observe the error message.
4. Explain when SQLite might become a better buffer than JSON Lines.

## ✅ Knowledge Check

1. Why can a Python list lose unsent readings?
2. Why is JSON Lines easier to append than one large JSON array?
3. Which function protects the buffer from unsupported records?
4. Why should idempotency keys avoid real serial numbers?
5. What does `schema_version` prepare the project for?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: process restart, append one object per line, validate_record, privacy, migration
  WATCH: confusing durable with permanent
END

PRACTICE
BEGIN
  CONSIDER: voltage range, file reading, invalid JSON, query needs
  WATCH: swallowing corrupt buffer records silently
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [JSON Lines format](https://jsonlines.org/)

## 🧭 Takeaways

- Durable local buffers survive process restarts better than memory-only lists.
- JSON Lines is a practical first format for appendable pending work.
- Buffer records still need validation, versioning, and privacy discipline.

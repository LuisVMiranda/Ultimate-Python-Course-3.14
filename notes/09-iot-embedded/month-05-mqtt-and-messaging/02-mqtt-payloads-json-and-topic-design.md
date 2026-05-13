# MQTT Payloads, JSON, and Topic Design

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build compact JSON payloads for sensor readings.
- Design MQTT topic names that are readable and privacy-aware.
- Separate payload validation from topic construction.
- Explain why topic names and payloads should not duplicate sensitive identifiers.

## 🧠 Layman Explanation

An MQTT message has two important parts: the label on the envelope and the note inside. The topic is the label. The payload is the note. Good systems keep both clear, small, and safe to share with the right audience.

> Key mental model: use topics for routing and payloads for data, but avoid placing secrets or private identifiers in either one.

## 🌍 Why This Matters

In real IoT systems, messages may pass through brokers, logs, dashboards, storage jobs, and support tools. A sloppy topic like `factory/customer-acme/device-serial-123456/temperature` can expose private business details even if the JSON payload is clean.

| Design area | Better habit | Risky habit |
|---|---|---|
| Topic | `site-a/zone-2/temperature` | Full address, username, serial number |
| Payload | Validated numeric fields | Raw untrusted strings |
| Units | Explicit field names | Guessing from context |
| Schema | Stable required fields | Changing keys without version thinking |

## 📚 Concept Walkthrough

A beginner-friendly sensor message should answer:

- What kind of reading is this?
- What unit does the value use?
- When was it sampled?
- Is the reading valid enough to publish?
- Does the message avoid secrets and real identifiers?

Topic names should be predictable but not overly detailed. Payloads should include the reading data, but no broker credentials, usernames, exact private locations, or real device serial numbers.

## 💻 Code Example

```python
import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SensorReading:
    site_code: str
    zone_code: str
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str


def clean_topic_segment(value: str) -> str:
    segment = value.strip().lower().replace("_", "-")
    if not segment or any(character in segment for character in " #+"):
        raise ValueError(f"unsafe topic segment: {value!r}")
    if len(segment) > 32:
        raise ValueError("topic segment is too long for this course example")
    return segment


def build_topic(reading: SensorReading) -> str:
    parts = [
        clean_topic_segment(reading.site_code),
        clean_topic_segment(reading.zone_code),
        clean_topic_segment(reading.sensor_kind),
    ]
    return "/".join(parts)


def validate_reading(reading: SensorReading) -> None:
    if reading.sensor_kind not in {"temperature", "humidity", "battery"}:
        raise ValueError("unsupported sensor kind")
    if reading.unit not in {"celsius", "percent", "volt"}:
        raise ValueError("unsupported unit")
    if not -40.0 <= reading.value <= 100.0:
        raise ValueError("reading outside beginner example range")
    if "@" in reading.site_code or "serial" in reading.site_code.lower():
        raise ValueError("site_code appears to contain private identity data")


def build_payload(reading: SensorReading) -> str:
    validate_reading(reading)
    public_payload = {
        "sensor_kind": reading.sensor_kind,
        "value": reading.value,
        "unit": reading.unit,
        "sampled_at": reading.sampled_at,
        "schema_version": 1,
    }
    return json.dumps(public_payload, separators=(",", ":"), sort_keys=True)


def main() -> None:
    reading = SensorReading(
        site_code="site-a",
        zone_code="greenhouse-2",
        sensor_kind="temperature",
        value=23.4,
        unit="celsius",
        sampled_at="2026-05-07T12:00:00Z",
    )

    print(build_topic(reading))
    print(build_payload(reading))
    print(asdict(reading)["sensor_kind"])


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Using topic names as a dumping ground for every detail about the device.
- Forgetting units and forcing subscribers to guess what a number means.
- Publishing invalid readings and hoping subscribers filter them later.
- Storing secrets in JSON payloads because the message is "only internal."

## 💡 Reminder

The broker may route your message through logs and tools. Design topics and payloads as if authorized teammates may inspect them later.

## 🧼 Clean-Code Lens

- Keep `build_topic()` and `build_payload()` separate.
- Validate data before JSON encoding.
- Use explicit field names such as `value` and `unit`.
- Include a simple schema version when payload shape may evolve.

## 🧪 Practice Tasks

1. Add a `status` field that can be `ok`, `warning`, or `error`.
2. Add a topic segment for environment type, such as `lab` or `field`.
3. Reject payloads with empty timestamps.
4. Write a privacy review checklist for topic and payload design.

## ✅ Knowledge Check

1. What should a topic usually describe?
2. What should the payload usually contain?
3. Why are units important in sensor payloads?
4. Why is a schema version useful?
5. What private data should be avoided in topics and payloads?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: routing label, reading data, units, versioning, privacy
  WATCH: hiding credentials or serial numbers in either topic or payload
END

PRACTICE
BEGIN
  CONSIDER: allowed status set, segment validation, timestamp check
  WATCH: changing payload shape without documenting it
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [OASIS MQTT Version 5.0 specification: Topic Names and Topic Filters](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html#_Toc3901246)
- [Eclipse Paho MQTT Python Client documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/index.html)

## 🧭 Takeaways

- Topics route messages; payloads carry data.
- Sensor payloads need units, validation, and stable field names.
- Privacy-aware MQTT design starts before any real broker connection.

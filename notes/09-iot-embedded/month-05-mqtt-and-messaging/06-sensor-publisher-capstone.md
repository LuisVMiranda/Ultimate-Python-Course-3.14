# Sensor Publisher Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine topic design, JSON payloads, validation, queue limits, fake publishing, and reports.
- Build a simulated MQTT sensor publisher that runs without network access.
- Run deterministic tests for valid publishes, invalid readings, retry behavior, and privacy-safe reports.
- Explain what must change before using Paho with a real broker.

## 🧠 Layman Explanation

This capstone is a practice version of a connected sensor. It creates readings, checks them, turns them into MQTT-style publish requests, sends them through a fake client, and writes a local report. The network boundary stays simulated so you can prove the application behavior first.

> Key mental model: a good sensor publisher validates before publish, limits offline work, and reports safely without leaking broker or device secrets.

## 🌍 Why This Matters

A portfolio IoT publisher should show more than "connect and send." It should show topic discipline, payload shape, safe configuration, retry limits, privacy-aware reporting, and tests that run on any machine. Those habits matter before the project ever touches a physical sensor or broker.

| Capstone part | Professional habit |
|---|---|
| Reading validation | Bad data stops before publish |
| Topic builder | Routing stays predictable and privacy-aware |
| JSON payload | Data is explicit, compact, and versioned |
| Fake MQTT client | Network boundary is replaceable |
| Bounded retry | Offline broker cannot grow work forever |
| Report writer | Public artifact omits secrets and real identifiers |
| Test mode | Rules can be checked without hardware or network |

## 📚 Concept Walkthrough

The capstone has six layers:

1. A `SensorReading` object represents one measured value.
2. Validation rejects bad units, ranges, and unsafe topic segments.
3. A payload builder creates compact JSON.
4. A publisher creates MQTT-style requests and calls a fake client.
5. A retry loop handles temporary broker failure with a bounded attempt count.
6. A report writer saves safe counts and notes for portfolio evidence.

## 💻 Code Example

```python
import argparse
import json
import unittest
from collections import deque
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class SensorReading:
    site_code: str
    zone_code: str
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str


@dataclass(frozen=True)
class PublishRequest:
    topic: str
    payload: str
    qos: int
    retain: bool
    attempts: int = 0


@dataclass(frozen=True)
class PublishResult:
    accepted: bool
    reason: str


@dataclass
class FakeMqttClient:
    failures_before_success: int = 0
    calls: list[PublishRequest] = field(default_factory=list)

    def publish(self, request: PublishRequest) -> PublishResult:
        if self.failures_before_success > 0:
            self.failures_before_success -= 1
            return PublishResult(False, "simulated broker unavailable")
        self.calls.append(request)
        return PublishResult(True, "accepted")


@dataclass
class PublishReport:
    accepted_count: int
    rejected_count: int
    queued_count: int
    dropped_count: int
    rejection_reasons: list[str]
    privacy_note: str


def clean_topic_segment(value: str) -> str:
    segment = value.strip().lower().replace("_", "-")
    if not segment or any(character in segment for character in " #+"):
        raise ValueError(f"unsafe topic segment: {value!r}")
    if any(word in segment for word in ["password", "secret", "serial", "user"]):
        raise ValueError("topic segment appears to contain private data")
    return segment


def build_topic(reading: SensorReading) -> str:
    return "/".join(
        [
            clean_topic_segment(reading.site_code),
            clean_topic_segment(reading.zone_code),
            clean_topic_segment(reading.sensor_kind),
        ]
    )


def validate_reading(reading: SensorReading) -> None:
    allowed_units = {"temperature": "celsius", "humidity": "percent", "battery": "volt"}
    expected_unit = allowed_units.get(reading.sensor_kind)
    if expected_unit is None:
        raise ValueError("unsupported sensor kind")
    if reading.unit != expected_unit:
        raise ValueError("unit does not match sensor kind")
    if not reading.sampled_at.endswith("Z"):
        raise ValueError("timestamp should be an explicit UTC-style demo value")
    if reading.sensor_kind == "temperature" and not -40.0 <= reading.value <= 85.0:
        raise ValueError("temperature outside expected device range")
    if reading.sensor_kind == "humidity" and not 0.0 <= reading.value <= 100.0:
        raise ValueError("humidity outside expected device range")
    if reading.sensor_kind == "battery" and not 0.0 <= reading.value <= 5.5:
        raise ValueError("battery voltage outside expected device range")


def build_payload(reading: SensorReading) -> str:
    validate_reading(reading)
    payload = {
        "sensor_kind": reading.sensor_kind,
        "value": reading.value,
        "unit": reading.unit,
        "sampled_at": reading.sampled_at,
        "schema_version": 1,
    }
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def build_request(reading: SensorReading) -> PublishRequest:
    topic = build_topic(reading)
    payload = build_payload(reading)
    retain = reading.sensor_kind == "battery"
    return PublishRequest(topic=topic, payload=payload, qos=1, retain=retain)


def publish_with_retries(
    client: FakeMqttClient,
    requests: list[PublishRequest],
    *,
    max_queue_items: int,
    max_attempts: int,
) -> tuple[list[PublishRequest], int]:
    queue: deque[PublishRequest] = deque()
    for request in requests:
        if len(queue) >= max_queue_items:
            raise OverflowError("publish queue exceeded safe size")
        queue.append(request)

    accepted: list[PublishRequest] = []
    dropped = 0

    while queue:
        request = queue.popleft()
        result = client.publish(request)
        if result.accepted:
            accepted.append(request)
            continue

        next_request = PublishRequest(
            topic=request.topic,
            payload=request.payload,
            qos=request.qos,
            retain=request.retain,
            attempts=request.attempts + 1,
        )
        if next_request.attempts >= max_attempts:
            dropped += 1
            continue
        queue.append(next_request)

    return accepted, dropped


def run_publisher(readings: list[SensorReading], client: FakeMqttClient) -> PublishReport:
    requests: list[PublishRequest] = []
    rejections: list[str] = []

    for reading in readings:
        try:
            requests.append(build_request(reading))
        except ValueError as exc:
            rejections.append(str(exc))

    accepted, dropped = publish_with_retries(client, requests, max_queue_items=10, max_attempts=3)
    return PublishReport(
        accepted_count=len(accepted),
        rejected_count=len(rejections),
        queued_count=0,
        dropped_count=dropped,
        rejection_reasons=rejections,
        privacy_note="Simulated MQTT only; no broker host, username, password, or real device ID recorded.",
    )


def write_report(report: PublishReport, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return output_path


def demo(output_path: Path) -> Path:
    readings = [
        SensorReading("site-a", "zone-2", "temperature", 22.6, "celsius", "2026-05-07T12:00:00Z"),
        SensorReading("site-a", "zone-2", "humidity", 48.0, "percent", "2026-05-07T12:00:05Z"),
        SensorReading("site-a", "zone-2", "battery", 3.8, "volt", "2026-05-07T12:00:10Z"),
        SensorReading("site-a", "zone-2", "temperature", 200.0, "celsius", "2026-05-07T12:00:15Z"),
    ]
    report = run_publisher(readings, FakeMqttClient(failures_before_success=1))
    return write_report(report, output_path)


class SensorPublisherTests(unittest.TestCase):
    def test_builds_privacy_aware_request(self) -> None:
        reading = SensorReading("site-a", "zone-2", "temperature", 21.5, "celsius", "2026-05-07T12:00:00Z")
        request = build_request(reading)
        self.assertEqual(request.topic, "site-a/zone-2/temperature")
        self.assertNotIn("password", request.topic)

    def test_rejects_invalid_reading_before_publish(self) -> None:
        client = FakeMqttClient()
        report = run_publisher(
            [SensorReading("site-a", "zone-2", "humidity", 150.0, "percent", "2026-05-07T12:00:00Z")],
            client,
        )
        self.assertEqual(report.rejected_count, 1)
        self.assertEqual(client.calls, [])

    def test_retries_temporary_failure(self) -> None:
        client = FakeMqttClient(failures_before_success=1)
        report = run_publisher(
            [SensorReading("site-a", "zone-2", "battery", 3.7, "volt", "2026-05-07T12:00:00Z")],
            client,
        )
        self.assertEqual(report.accepted_count, 1)
        self.assertEqual(report.dropped_count, 0)

    def test_drops_after_retry_limit(self) -> None:
        client = FakeMqttClient(failures_before_success=5)
        report = run_publisher(
            [SensorReading("site-a", "zone-2", "temperature", 20.0, "celsius", "2026-05-07T12:00:00Z")],
            client,
        )
        self.assertEqual(report.accepted_count, 0)
        self.assertEqual(report.dropped_count, 1)

    def test_report_omits_secrets(self) -> None:
        path = write_report(
            PublishReport(1, 0, 0, 0, [], "Simulated MQTT only; no broker host, username, password, or real device ID recorded."),
            Path(".verification-temp/iot-month05-demo/report.json"),
        )
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("mqtt://", text)
        self.assertNotIn("real-device", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the simulated MQTT sensor publisher.")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    parser.add_argument("--output", default=".verification-temp/iot-month05-demo/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["sensor-publisher"], exit=False)
        return

    report_path = demo(Path(args.output))
    print(f"Wrote simulated MQTT report to {report_path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Connecting Paho before topic, payload, and retry behavior have local tests.
- Reporting real broker hosts, usernames, passwords, or device identifiers.
- Retrying forever when the broker is unavailable.
- Publishing invalid readings and expecting subscribers to clean up every mistake.
- Forgetting that QoS 1 subscribers may still need duplicate handling.

## 💡 Reminder

The capstone proves application behavior, not real broker security. Treat real MQTT integration as a separate deployment review.

## 🧼 Clean-Code Lens

- Keep validation, topic building, payload building, publishing, retrying, and reporting separate.
- Keep the fake client behind the same small boundary a future Paho adapter would use.
- Bound retry attempts and queue size.
- Default to local demo and test modes, not live network publishing.

## 🧪 Practice Tasks

1. Add a `status` sensor kind with retained messages.
2. Add a fake duplicate publish and explain how subscribers should handle it.
3. Add a `--failures-before-success` argument for demos.
4. Draft a real-broker readiness checklist covering TLS, credentials, ACLs, topic names, payload privacy, and monitoring.

## ✅ Knowledge Check

1. Which function prevents bad readings from being published?
2. Why does the capstone retain battery messages but not all telemetry?
3. How does the retry loop avoid unbounded work?
4. Why does the report avoid broker hostnames and credentials?
5. What must be reviewed before replacing `FakeMqttClient` with Paho?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: validate_reading, current-state retain, max_attempts, privacy
  WATCH: treating fake publish success as real broker readiness
END

PRACTICE
BEGIN
  CONSIDER: sensor rules, duplicate idempotency, argparse, deployment checklist
  WATCH: adding live network behavior to default demo mode
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [OASIS MQTT Version 5.0 specification](https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html)
- [Eclipse Paho MQTT Python Client documentation](https://eclipse.dev/paho/files/paho.mqtt.python/html/index.html)

## 🧭 Takeaways

- A professional MQTT publisher validates, publishes, retries, and reports through clear boundaries.
- Fake clients make core behavior testable without hardware, credentials, or network access.
- Real broker integration needs a separate security, privacy, and reliability review.

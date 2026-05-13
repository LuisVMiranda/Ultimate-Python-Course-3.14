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
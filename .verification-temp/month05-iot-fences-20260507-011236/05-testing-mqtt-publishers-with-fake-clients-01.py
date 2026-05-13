import json
import unittest
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Reading:
    topic: str
    value: float
    unit: str


@dataclass(frozen=True)
class PublishResult:
    accepted: bool
    reason: str


@dataclass
class FakeMqttClient:
    fail_next: bool = False
    calls: list[tuple[str, str, int, bool]] = field(default_factory=list)

    def publish(self, topic: str, payload: str, qos: int, retain: bool) -> PublishResult:
        if self.fail_next:
            self.fail_next = False
            return PublishResult(False, "simulated broker unavailable")
        self.calls.append((topic, payload, qos, retain))
        return PublishResult(True, "accepted")


def validate_reading(reading: Reading) -> None:
    if not reading.topic.startswith("site-a/"):
        raise ValueError("topic must stay inside the allowed demo prefix")
    if reading.unit not in {"celsius", "percent", "volt"}:
        raise ValueError("unsupported unit")
    if not -40.0 <= reading.value <= 100.0:
        raise ValueError("reading outside expected demo range")


def publish_reading(client: FakeMqttClient, reading: Reading) -> PublishResult:
    validate_reading(reading)
    payload = json.dumps(
        {"value": reading.value, "unit": reading.unit, "schema_version": 1},
        separators=(",", ":"),
        sort_keys=True,
    )
    return client.publish(reading.topic, payload, qos=1, retain=False)


class PublisherTests(unittest.TestCase):
    def test_publishes_valid_reading(self) -> None:
        client = FakeMqttClient()
        result = publish_reading(client, Reading("site-a/zone-2/temperature", 22.0, "celsius"))
        self.assertTrue(result.accepted)
        self.assertEqual(len(client.calls), 1)

    def test_rejects_bad_topic(self) -> None:
        client = FakeMqttClient()
        with self.assertRaises(ValueError):
            publish_reading(client, Reading("private/home/temperature", 22.0, "celsius"))
        self.assertEqual(client.calls, [])

    def test_reports_publish_failure(self) -> None:
        client = FakeMqttClient(fail_next=True)
        result = publish_reading(client, Reading("site-a/zone-2/humidity", 50.0, "percent"))
        self.assertFalse(result.accepted)
        self.assertIn("unavailable", result.reason)

    def test_payload_contains_schema_version(self) -> None:
        client = FakeMqttClient()
        publish_reading(client, Reading("site-a/zone-2/battery", 3.7, "volt"))
        payload = json.loads(client.calls[0][1])
        self.assertEqual(payload["schema_version"], 1)


if __name__ == "__main__":
    unittest.main()
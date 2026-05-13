# Testing MQTT Publishers with Fake Clients

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why publisher logic should be tested without a broker.
- Create a fake MQTT client with the same small publish boundary your app needs.
- Test topic, payload, queue, and failure behavior with `unittest`.
- Keep network behavior outside deterministic beginner tests.

## 🧠 Layman Explanation

You do not need a real post office to test whether your envelope is addressed correctly and your letter contains the right information. You can test the preparation steps first. Later, you test the real delivery service separately.

> Key mental model: fake clients test your application contract; real broker tests prove network integration later.

## 🌍 Why This Matters

Tests that depend on a public broker can fail because of Wi-Fi, rate limits, credentials, outages, or someone else's broker policy. Professional IoT code keeps message preparation and publishing boundaries separate so most behavior can be checked locally.

| Test target | Fake-client test can verify | Real-broker test still needed later |
|---|---|---|
| Topic builder | Valid segments and privacy rules | Broker topic permissions |
| Payload builder | JSON shape and validation | Broker payload size policy |
| Publish wrapper | Retry and error handling | Actual network connection |
| Report writer | Sanitized output | Operational log pipeline |

## 📚 Concept Walkthrough

A testable publisher should accept a small object with a `publish(topic, payload, qos, retain)` method. In production, that object might wrap Paho. In tests, it can be a fake class that records calls or simulates failure.

The important skill is the boundary: your core application should not depend on a global network client or a live broker just to verify validation rules.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Making tests require a public broker or active internet connection.
- Testing only successful publish calls and skipping validation failures.
- Letting the fake client behave very differently from the real adapter boundary.
- Forgetting to assert that invalid messages were not published.

## 💡 Reminder

A fake client does not replace integration testing. It protects the application rules before integration testing begins.

## 🧼 Clean-Code Lens

- Keep the publish boundary small.
- Test success, validation failure, and broker failure paths.
- Assert both returned results and recorded side effects.
- Keep live network tests separate from default test mode.

## 🧪 Practice Tasks

1. Add a test for unsupported units.
2. Add a `retain=True` status publisher and test that only status topics retain.
3. Add a fake client that records timestamps without using real time.
4. Write a note explaining what a later integration test should check with Paho.

## ✅ Knowledge Check

1. Why are fake clients useful for MQTT publisher tests?
2. What does a fake client not prove?
3. Why should invalid readings leave `client.calls` empty?
4. Why should network tests be separate from default beginner tests?
5. What should the fake publish method record?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: local contract, integration limits, no side effect on invalid data
  WATCH: treating fake tests as proof of broker permissions
END

PRACTICE
BEGIN
  CONSIDER: unit validation, retain rule, fake clock, Paho connection test
  WATCH: live network dependency in default tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Eclipse Paho MQTT Python Client documentation: publish and callbacks](https://eclipse.dev/paho/files/paho.mqtt.python/html/client.html)

## 🧭 Takeaways

- Most publisher rules can be tested without network access.
- Fake clients protect topic, payload, validation, and failure behavior.
- Live broker checks belong in a separate integration stage.

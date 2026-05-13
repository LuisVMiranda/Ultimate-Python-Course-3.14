# Testing Offline Buffers With Fake Networks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why offline behavior needs tests before hardware or real networks.
- Use fake network clients to simulate failure and recovery.
- Test buffering, replay, duplicate handling, and privacy-safe reports.
- Keep tests deterministic and local-only.

## 🧠 Layman Explanation

Testing offline behavior with a real network is like testing an umbrella by waiting for random weather. A fake network lets you create rain, stop it, and repeat the same scenario every time.

> Key mental model: fake networks make failure paths normal practice instead of rare surprises.

## 🌍 Why This Matters

Many bugs hide in recovery paths. A device may work perfectly when connected but fail after a reboot, duplicate readings after reconnecting, or drop data without reporting it. Fake clients let learners prove these rules on any machine.

| Test target | Fake behavior |
|---|---|
| Network unavailable | Sender returns `False` |
| Recovery | Sender fails first, then succeeds |
| Duplicate replay | Receiver remembers accepted keys |
| Buffer persistence | File is loaded after a new object is created |
| Privacy report | Text excludes secrets and real identifiers |

## 📚 Concept Walkthrough

Good offline-buffer tests usually cover:

1. Valid readings are buffered when the network fails.
2. Invalid readings are rejected before storage.
3. Pending records replay when the fake network recovers.
4. Duplicate keys do not create duplicate accepted payloads.
5. Reports show counts and omit sensitive values.

## 💻 Code Example

```python
import json
import unittest
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class PendingReading:
    idempotency_key: str
    value: float
    unit: str


@dataclass
class FakeNetwork:
    available: bool
    accepted_keys: set[str] = field(default_factory=set)

    def send(self, reading: PendingReading) -> bool:
        if not self.available:
            return False
        self.accepted_keys.add(reading.idempotency_key)
        return True


class TinyBuffer:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, reading: PendingReading) -> None:
        if reading.unit != "celsius" or not -40.0 <= reading.value <= 85.0:
            raise ValueError("invalid temperature reading")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(asdict(reading), sort_keys=True) + "\n")

    def load(self) -> list[PendingReading]:
        if not self.path.exists():
            return []
        readings: list[PendingReading] = []
        with self.path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    readings.append(PendingReading(**json.loads(line)))
        return readings

    def replace(self, readings: list[PendingReading]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            for reading in readings:
                file.write(json.dumps(asdict(reading), sort_keys=True) + "\n")


def collect_or_buffer(reading: PendingReading, network: FakeNetwork, buffer: TinyBuffer) -> str:
    if network.send(reading):
        return "sent"
    buffer.append(reading)
    return "buffered"


def replay_buffer(buffer: TinyBuffer, network: FakeNetwork) -> int:
    remaining: list[PendingReading] = []
    sent = 0
    for reading in buffer.load():
        if reading.idempotency_key in network.accepted_keys:
            sent += 1
            continue
        if network.send(reading):
            sent += 1
        else:
            remaining.append(reading)
    buffer.replace(remaining)
    return sent


class OfflineBufferTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = Path(".verification-temp/iot-month06-tests/pending.jsonl")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8")

    def test_buffers_when_network_is_down(self) -> None:
        buffer = TinyBuffer(self.path)
        network = FakeNetwork(available=False)
        state = collect_or_buffer(PendingReading("demo-001", 21.0, "celsius"), network, buffer)
        self.assertEqual(state, "buffered")
        self.assertEqual(len(buffer.load()), 1)

    def test_rejects_invalid_before_storage(self) -> None:
        buffer = TinyBuffer(self.path)
        with self.assertRaises(ValueError):
            buffer.append(PendingReading("demo-002", 200.0, "celsius"))
        self.assertEqual(buffer.load(), [])

    def test_replays_after_recovery(self) -> None:
        buffer = TinyBuffer(self.path)
        buffer.append(PendingReading("demo-003", 22.5, "celsius"))
        sent = replay_buffer(buffer, FakeNetwork(available=True))
        self.assertEqual(sent, 1)
        self.assertEqual(buffer.load(), [])

    def test_duplicate_key_does_not_remain_pending(self) -> None:
        buffer = TinyBuffer(self.path)
        buffer.append(PendingReading("demo-004", 23.0, "celsius"))
        network = FakeNetwork(available=True, accepted_keys={"demo-004"})
        sent = replay_buffer(buffer, network)
        self.assertEqual(sent, 1)
        self.assertEqual(buffer.load(), [])


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only the happy path where the network is available.
- Letting tests call a real broker, API, or device.
- Using real time delays that make tests slow and flaky.
- Forgetting to create fresh local test files for each test.
- Checking only that a send was attempted, not that pending records changed correctly.

## 💡 Reminder

A fake network should be small, predictable, and strict enough to reveal bad assumptions.

## 🧼 Clean-Code Lens

- Use `setUp()` to reset local test state.
- Test the buffer after each operation, not just the returned status.
- Keep fake clients simpler than production clients.
- Avoid real credentials, real hostnames, and live network calls in beginner tests.

## 🧪 Practice Tasks

1. Add a test for network down during replay.
2. Add a report string and assert it does not contain `password`.
3. Add a humidity reading type and test its range.
4. Explain why fake networks should not become too clever.

## ✅ Knowledge Check

1. Why is a fake network useful for offline-buffer testing?
2. Which test proves invalid data is not stored?
3. Why does `setUp()` rewrite the buffer file?
4. What does the duplicate-key test protect against?
5. Why should beginner tests avoid live brokers?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: deterministic failure, assertRaises, clean fixture, idempotency, local-only safety
  WATCH: tests that pass only when Wi-Fi behaves
END

PRACTICE
BEGIN
  CONSIDER: remaining pending records, privacy text, validation rules, fake-client simplicity
  WATCH: hiding production complexity inside test doubles
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Offline behavior deserves first-class tests.
- Fake networks make failure and recovery repeatable.
- Tests should inspect buffer contents, replay results, and privacy boundaries.

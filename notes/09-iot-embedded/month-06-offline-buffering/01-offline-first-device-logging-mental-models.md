# Offline-First Device Logging Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain offline buffering in everyday language.
- Separate online, offline, buffered, sent, and dropped states.
- Build a small simulated logger that chooses between sending and buffering.
- Identify reliability, privacy, and storage risks in disconnected devices.

## 🧠 Layman Explanation

An offline-first device behaves like a delivery driver with a notebook. If the road is open, the package is delivered immediately. If the road is closed, the driver writes down the package details, keeps the list short enough to manage, and tries again later.

> Key mental model: offline buffering is a promise to preserve important work temporarily, not permission to collect unlimited data forever.

## 🌍 Why This Matters

Real devices often run in weak Wi-Fi, remote buildings, vehicles, factories, farms, clinics, and homes where connectivity can disappear. A professional program must decide what to do when the network is unavailable before the outage happens.

| Device situation | Bad habit | Professional habit |
|---|---|---|
| Short outage | Crash or lose readings silently | Buffer valid readings locally |
| Long outage | Store everything forever | Bound storage and report drops |
| Flaky network | Retry in a tight loop | Pace retries and keep working |
| Sensitive location | Save real device IDs everywhere | Use privacy-safe labels |

## 📚 Concept Walkthrough

Offline-first logging has a few clear states:

| State | Meaning | Example action |
|---|---|---|
| `sent` | Network accepted the reading | Count it as delivered |
| `buffered` | Network unavailable, reading saved locally | Replay later |
| `dropped` | Reading was invalid or buffer was full | Record a reason |
| `waiting` | Device should retry later | Avoid busy waiting |

The important design move is to make these states explicit. If the code only says `try/except`, a learner cannot tell whether the reading was saved, lost, retried, or rejected.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str


@dataclass
class FakeNetwork:
    available: bool
    sent_payloads: list[str]

    def send(self, payload: str) -> bool:
        if not self.available:
            return False
        self.sent_payloads.append(payload)
        return True


@dataclass
class LoggingDecision:
    state: str
    reason: str
    buffered_count: int
    sent_count: int


def validate_reading(reading: Reading) -> None:
    if reading.sensor_kind != "temperature":
        raise ValueError("only temperature is supported in this first model")
    if reading.unit != "celsius":
        raise ValueError("temperature readings must use celsius")
    if not -40.0 <= reading.value <= 85.0:
        raise ValueError("temperature outside expected device range")
    if not reading.sampled_at.endswith("Z"):
        raise ValueError("timestamp should use a simple UTC-style demo format")


def encode_payload(reading: Reading) -> str:
    validate_reading(reading)
    return f"{reading.sampled_at}|{reading.sensor_kind}|{reading.value:.1f}|{reading.unit}"


def log_reading(reading: Reading, network: FakeNetwork, buffer: list[str], max_buffer_size: int) -> LoggingDecision:
    try:
        payload = encode_payload(reading)
    except ValueError as exc:
        return LoggingDecision("dropped", str(exc), len(buffer), len(network.sent_payloads))

    if network.send(payload):
        return LoggingDecision("sent", "network accepted reading", len(buffer), len(network.sent_payloads))

    if len(buffer) >= max_buffer_size:
        return LoggingDecision("dropped", "offline buffer is full", len(buffer), len(network.sent_payloads))

    buffer.append(payload)
    return LoggingDecision("buffered", "network unavailable; saved for replay", len(buffer), len(network.sent_payloads))


def demo() -> None:
    readings = [
        Reading("temperature", 22.4, "celsius", "2026-05-07T12:00:00Z"),
        Reading("temperature", 23.1, "celsius", "2026-05-07T12:00:05Z"),
        Reading("temperature", 140.0, "celsius", "2026-05-07T12:00:10Z"),
    ]
    network = FakeNetwork(available=False, sent_payloads=[])
    buffer: list[str] = []

    for reading in readings:
        decision = log_reading(reading, network, buffer, max_buffer_size=2)
        print(f"{decision.state}: {decision.reason}")

    network.available = True
    while buffer:
        payload = buffer.pop(0)
        network.send(payload)

    print(f"sent={len(network.sent_payloads)} buffered={len(buffer)}")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Treating offline mode as an unexpected exception instead of a normal device state.
- Buffering invalid data and hoping the server will clean it later.
- Forgetting to define what happens when the buffer is full.
- Saving real serial numbers, names, rooms, or patient/customer details in beginner logs.
- Retrying immediately in a tight loop while the network is still down.

## 💡 Reminder

Name the outcome of every reading: sent, buffered, waiting, or dropped.

## 🧼 Clean-Code Lens

- Keep validation separate from network sending.
- Return explicit state objects instead of vague booleans.
- Bound local buffers from the first design.
- Use privacy-safe labels in examples and reports.

## 🧪 Practice Tasks

1. Add a humidity reading type with percent validation.
2. Change the buffer size to `1` and explain which reading is dropped.
3. Add a `waiting` state for readings that should be retried after a delay.
4. Write a short paragraph explaining why "retry forever" is dangerous on a small device.

## ✅ Knowledge Check

1. Why is offline buffering a normal device state instead of only an exception path?
2. Which function rejects readings before they can be sent or buffered?
3. Why does the example keep `max_buffer_size` explicit?
4. What privacy mistake could happen if real device labels were stored?
5. Why should retry behavior avoid tight loops?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: outage, validate_reading, bounded storage, privacy-safe labels, retry pacing
  WATCH: assuming buffered means delivered
END

PRACTICE
BEGIN
  CONSIDER: unit range, buffer capacity, state names, power and storage limits
  WATCH: storing unlimited readings
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)

## 🧭 Takeaways

- Offline buffering preserves valid work during temporary network failure.
- Every reading should have an explicit outcome.
- Professional device code bounds local storage and avoids private identifiers.

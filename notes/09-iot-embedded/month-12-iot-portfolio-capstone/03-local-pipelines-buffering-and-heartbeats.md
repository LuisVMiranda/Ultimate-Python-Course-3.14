# Local Pipelines, Buffering, And Heartbeats

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small local monitoring pipeline around recent readings.
- Use bounded memory so a long-running monitor does not grow forever.
- Detect stale devices with a fake clock and heartbeat-style timestamps.
- Avoid busy waits, hidden threads, and unbounded retry loops in beginner IoT examples.

## 🧠 Layman Explanation

A monitoring pipeline is like a small conveyor belt. Good readings move forward, bad readings go into a rejection bin, and the monitor keeps only the recent items it needs. A heartbeat is the system asking, "Has this device checked in recently enough that I still trust its status?"

> Key mental model: a monitor should remember enough to make decisions, not everything forever.

This lesson does not start threads or connect to a broker. It teaches the core rules using local lists and a fake clock so behavior is deterministic.

## 🌍 Why This Matters

Small devices and edge services often have limited memory, limited power, and unreliable connections. A program that stores every reading forever, polls constantly, or retries without pacing can become the problem it is trying to solve.

| Design choice | Bad habit avoided | Better habit |
|---|---|---|
| `deque(maxlen=...)` | Unbounded memory growth | Keep a recent window |
| Fake clock | Flaky time-based tests | Deterministic heartbeat checks |
| Explicit `ingest` method | Hidden loop side effects | Testable state transition |
| No background thread | Race-condition teaching too early | Clear synchronous pipeline |
| Status summaries | Raw data dumps | Operator-friendly output |

## 📚 Concept Walkthrough

The pipeline stores readings by device label. Each device gets a bounded history. When a new reading arrives, the monitor updates that device's history and later evaluates status.

The monitor can classify a device as:

- `ok`: recent and within normal teaching threshold.
- `warning`: recent but too hot or battery is low.
- `stale`: no recent reading inside the allowed heartbeat window.
- `unknown`: no accepted reading yet.

Using a fake `now` value makes this lesson testable. Real programs may use `time.monotonic()` for elapsed time, but tests should not depend on waiting in real time.

## 💻 Code Example

```python
from collections import deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Reading:
    device_label: str
    timestamp: float
    temperature_c: float
    battery_percent: int | None = None


@dataclass
class DeviceWindow:
    readings: deque[Reading] = field(default_factory=lambda: deque(maxlen=5))


@dataclass(frozen=True)
class DeviceStatus:
    label: str
    state: str
    reason: str


class LocalMonitor:
    def __init__(self, stale_after_seconds: float = 60.0, hot_celsius: float = 30.0) -> None:
        self.stale_after_seconds = stale_after_seconds
        self.hot_celsius = hot_celsius
        self._windows: dict[str, DeviceWindow] = {}

    def ingest(self, reading: Reading) -> None:
        window = self._windows.setdefault(reading.device_label, DeviceWindow())
        window.readings.append(reading)

    def status_for(self, label: str, now: float) -> DeviceStatus:
        window = self._windows.get(label)
        if window is None or not window.readings:
            return DeviceStatus(label, "unknown", "no accepted readings")
        latest = window.readings[-1]
        age = now - latest.timestamp
        if age > self.stale_after_seconds:
            return DeviceStatus(label, "stale", f"latest reading is {age:.1f}s old")
        if latest.battery_percent is not None and latest.battery_percent < 20:
            return DeviceStatus(label, "warning", "battery is below 20 percent")
        if latest.temperature_c >= self.hot_celsius:
            return DeviceStatus(label, "warning", "temperature is above teaching threshold")
        return DeviceStatus(label, "ok", "latest reading is recent and normal")

    def all_statuses(self, expected_labels: list[str], now: float) -> list[DeviceStatus]:
        return [self.status_for(label, now) for label in expected_labels]


if __name__ == "__main__":
    monitor = LocalMonitor(stale_after_seconds=20.0)
    monitor.ingest(Reading("greenhouse-a", timestamp=100.0, temperature_c=21.5, battery_percent=88))
    monitor.ingest(Reading("freezer-demo", timestamp=70.0, temperature_c=3.0, battery_percent=95))
    for status in monitor.all_statuses(["greenhouse-a", "freezer-demo", "unknown-demo"], now=105.0):
        print(f"{status.label}: {status.state} - {status.reason}")
```

The example keeps a recent window instead of a full database. That is enough for this monitoring lesson. If a future project needs long-term analysis, then the storage design should become a deliberate topic.

## ⚠️ Common Mistakes

- Using `while True` loops in examples without a stop condition.
- Sleeping inside tests instead of injecting fake time.
- Keeping every reading forever in memory.
- Treating one missing heartbeat as proof that a real device is broken.
- Hiding alert decisions inside print statements instead of returning structured status.

## 💡 Reminder

Bounded state and fake time are beginner-friendly ways to teach reliability without creating flaky examples.

## 🧼 Clean-Code Lens

- Make `ingest` the only method that mutates monitor state.
- Return `DeviceStatus` instead of printing from deep logic.
- Use `deque(maxlen=...)` when only recent history matters.
- Pass `now` into status checks during tests.
- Keep thresholds configurable and named.

## 🧪 Practice Tasks

1. Change the window size to 3 and explain what data is intentionally forgotten.
2. Add a `cold_celsius` warning threshold for freezer-like devices.
3. Add a status count summary such as `ok=2 warning=1 stale=1`.
4. Write two fake-clock scenarios: one recent device and one stale device.
5. Explain when this local memory design would need to become persistent storage.

## ✅ Knowledge Check

1. Why is bounded memory important for monitoring systems?
2. What problem does a fake clock solve in tests?
3. Why should a heartbeat check return a status instead of directly sending an alert?
4. What is the difference between `stale` and `unknown` in this example?
5. Why does this lesson avoid background threads?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: long-running process, constrained memory, predictable resource use
END

CHECK 2
BEGIN
  CONSIDER: deterministic tests, no real sleeps, fast verification
END

CHECK 3
BEGIN
  CONSIDER: separation of decision and delivery, testability
END

CHECK 4
BEGIN
  CONSIDER: stale has old accepted data, unknown has no accepted data
END

CHECK 5
BEGIN
  CONSIDER: race conditions, teaching clarity, synchronous capstone
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Monitoring state should be bounded and explainable.
- Heartbeat logic is easiest to test when time is injected.
- Avoid concurrency until the learner has a clear synchronous design to protect.

# Efficient Local Processing and Bounded Memory

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why constrained devices should keep bounded recent history.
- Use a fixed-size window for local summaries.
- Separate raw samples from compact report data.
- Avoid unbounded lists in long-running simulated monitors.

## 🧠 Layman Explanation

A small device should not carry every receipt it has ever seen in its pockets. It should keep the few records it needs right now, summarize what matters, and store or send only what is useful.

> Key mental model: bounded memory turns "forever history" into "enough recent context."

## 🌍 Why This Matters

IoT programs often run for days, weeks, or months. A Python list that grows forever may look harmless in a five-sample demo and fail later in real service. Professional code sets limits before data growth becomes an outage.

| Pattern | Good use | Risk |
|---|---|---|
| Unbounded list | Small one-time scripts | Memory grows until restart or failure |
| Fixed window | Recent trend checks | Older context is intentionally discarded |
| Summary counters | Long-running totals | Less detail for later investigation |
| Local report | Portfolio evidence | Must avoid private identifiers |

## 📚 Concept Walkthrough

The standard-library `collections.deque` can hold a fixed number of recent items with `maxlen`. When the window is full, adding a new item discards the oldest item automatically.

## 💻 Code Example

```python
from collections import deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Reading:
    sensor_kind: str
    value: float
    unit: str


@dataclass
class BoundedReadingWindow:
    max_readings: int
    readings: deque[Reading] = field(init=False)

    def __post_init__(self) -> None:
        if self.max_readings <= 0:
            raise ValueError("max_readings must be positive")
        self.readings = deque(maxlen=self.max_readings)

    def add(self, reading: Reading) -> None:
        validate_reading(reading)
        self.readings.append(reading)

    def average(self, sensor_kind: str) -> float | None:
        values = [reading.value for reading in self.readings if reading.sensor_kind == sensor_kind]
        if not values:
            return None
        return sum(values) / len(values)

    def summary(self) -> dict[str, float | int | None]:
        return {
            "stored_readings": len(self.readings),
            "temperature_average_celsius": self.average("temperature"),
            "battery_average_volt": self.average("battery"),
        }


def validate_reading(reading: Reading) -> None:
    if reading.sensor_kind == "temperature" and reading.unit == "celsius" and -40.0 <= reading.value <= 85.0:
        return
    if reading.sensor_kind == "battery" and reading.unit == "volt" and 0.0 <= reading.value <= 5.5:
        return
    raise ValueError("unsupported or out-of-range reading")


window = BoundedReadingWindow(max_readings=3)
for reading in [
    Reading("temperature", 21.0, "celsius"),
    Reading("battery", 3.9, "volt"),
    Reading("temperature", 22.0, "celsius"),
    Reading("temperature", 23.0, "celsius"),
]:
    window.add(reading)

print(window.summary())
```

## ⚠️ Common Mistakes

- Keeping every sample in memory because the demo dataset is small.
- Summarizing invalid readings instead of rejecting them first.
- Using one mixed average across unrelated units.
- Forgetting that `maxlen` discards older readings by design.
- Writing reports with exact real device labels or locations.

## 💡 Reminder

Keep enough data for the decision you need, not every data point the device has ever seen.

## 🧼 Clean-Code Lens

- Use data classes for clear reading shape.
- Validate units and ranges before adding data to the window.
- Keep summary output compact and explicit.
- Choose limits as configuration, not hidden constants inside loops.

## 🧪 Practice Tasks

1. Add humidity readings with a 0-100 percent range.
2. Add a `minimum()` method for one sensor kind.
3. Track how many readings were discarded after the window filled.
4. Explain when a local database would be more appropriate than an in-memory window.

## ✅ Knowledge Check

1. Why is an unbounded list risky in a long-running monitor?
2. What does `deque(maxlen=...)` do when full?
3. Why does the example average by `sensor_kind`?
4. Why should validation happen before adding to the window?
5. What tradeoff does bounded memory make?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: memory growth, oldest item discard, units, validation before storage, recent context versus full history
  WATCH: preserving invalid data because it is convenient
END

PRACTICE
BEGIN
  CONSIDER: humidity rule, filtered values, discard counter, persistence/query needs
  WATCH: turning a bounded example into an unbounded archive
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in functions](https://docs.python.org/3.14/library/functions.html)

## 🧭 Takeaways

- Long-running monitors need memory limits.
- Fixed windows are useful for recent summaries and trend checks.
- Validation, units, and privacy still matter in performance-focused code.

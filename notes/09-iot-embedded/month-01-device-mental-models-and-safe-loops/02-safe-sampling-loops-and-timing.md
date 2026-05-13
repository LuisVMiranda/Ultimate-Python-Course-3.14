# Safe Sampling Loops and Timing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why device programs often run in loops.
- Use a bounded loop for beginner-safe sampling.
- Avoid busy-waiting and uncontrolled CPU usage.
- Separate timing behavior from reading and processing behavior.

## 🧠 Layman Explanation

A sensor logger is like someone checking a thermometer on a schedule. Checking once is not enough, but checking as fast as possible is wasteful and can hide bugs. A safe loop has a clear limit, a clear pause, and a clear job each time it wakes up.

> Key mental model: a device loop should breathe between samples.

## 🌍 Why This Matters

Real IoT programs care about timing because batteries, heat, network bills, storage, and user safety are affected by how often the program runs. Beginners often write `while True` too early. Professionals first build a bounded loop they can explain, test, and stop.

| Loop choice | What happens | Risk |
|---|---|---|
| No loop | Reads once | Misses trends |
| Tight endless loop | Reads as fast as possible | Wastes CPU and power |
| Bounded loop with sleep | Reads a known count with pauses | Good for practice and testing |
| Production service loop | Runs until stopped safely | Needs shutdown and monitoring |

## 📚 Concept Walkthrough

Python's `time.monotonic()` is useful for measuring elapsed time because it does not go backward when the system clock changes. `time.sleep()` lets the program pause instead of burning CPU between samples. In early IoT lessons, keep loops bounded by a sample count so examples always end.

When a loop touches devices or files, ask:

- How many samples should this run collect?
- How long should it wait between samples?
- What happens when a reading fails?
- Can this loop be tested without waiting for real seconds?

## 💻 Code Example

```python
from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic, sleep


@dataclass(frozen=True)
class Reading:
    value: float
    elapsed_seconds: float


def sample_loop(
    read_value: Callable[[], float],
    sample_count: int,
    delay_seconds: float,
    sleeper: Callable[[float], None] = sleep,
) -> list[Reading]:
    if sample_count < 1:
        raise ValueError("sample_count must be at least 1")
    if delay_seconds < 0:
        raise ValueError("delay_seconds cannot be negative")

    started = monotonic()
    readings: list[Reading] = []
    for index in range(sample_count):
        readings.append(Reading(value=read_value(), elapsed_seconds=monotonic() - started))
        if index < sample_count - 1:
            sleeper(delay_seconds)
    return readings


def main() -> None:
    values = iter([21.8, 22.0, 22.2])

    def fake_sensor() -> float:
        return next(values)

    readings = sample_loop(fake_sensor, sample_count=3, delay_seconds=0.1)
    for reading in readings:
        print(f"{reading.elapsed_seconds:.3f}s -> {reading.value:.1f} C")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Starting with `while True` before you have a stop condition.
- Calling `sleep()` inside functions that should be pure decision logic.
- Using system time for elapsed loop measurement when monotonic time is the better fit.
- Sleeping after the final sample and making tests slower than necessary.
- Ignoring invalid sample counts or negative delays.

## 💡 Reminder

Delay is part of the design, not a decoration added after the loop is already too fast.

## 🧼 Clean-Code Lens

- Inject the sleeper function so tests can skip real waiting.
- Validate loop settings before the loop starts.
- Keep the loop small: read, record, pause.
- Use `monotonic()` for elapsed timing.
- Avoid doing expensive work every sample unless you measured the need.

## 🧪 Practice Tasks

1. Add a maximum allowed `delay_seconds` and reject values above it.
2. Replace the fake sensor with a function that returns values from a list.
3. Add a `try` block around `read_value()` and decide how failed reads should be represented.
4. Explain why the loop skips sleeping after the last sample.

## ✅ Knowledge Check

1. Why is a tight endless loop risky for device-like programs?
2. Why is `monotonic()` useful for elapsed timing?
3. What does injecting `sleeper` make easier?
4. Which values should be validated before the loop runs?
5. Why does this lesson use a bounded loop first?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: CPU, battery, heat, unreadable logs
END

CHECK 2
BEGIN
  CONSIDER: elapsed time, system clock changes
END

CHECK 3
BEGIN
  CONSIDER: tests, fake sleep, no real delay
END

CHECK 4
BEGIN
  CONSIDER: sample_count, delay_seconds
END

CHECK 5
BEGIN
  CONSIDER: beginner safety, repeatability, examples finish
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: collections.abc](https://docs.python.org/3.14/library/collections.abc.html)
- [MicroPython documentation: time related functions](https://docs.micropython.org/en/latest/library/time.html)

## 🧭 Takeaways

- Device loops need limits, timing, and shutdown thinking.
- `sleep()` prevents a learning loop from burning CPU between samples.
- Injected readers and sleepers make timing code easier to test.

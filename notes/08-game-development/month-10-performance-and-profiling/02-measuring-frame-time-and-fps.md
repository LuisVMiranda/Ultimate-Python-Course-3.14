# Measuring Frame Time And FPS

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `time.perf_counter()` to measure short durations.
- Build a rolling frame-time meter.
- Explain the difference between instant, average, and worst-frame measurements.
- Keep performance logs local and free of private machine paths.

## 🧠 Layman Explanation

A stopwatch helps a coach see whether a runner is improving. A frame-time meter is the game's stopwatch. It watches how long each frame takes and turns the result into numbers you can compare.

> Key mental model: measure small durations with a clock designed for small durations.

## 🌍 Why This Matters

Game performance changes as levels, enemies, assets, and UI grow. Without measurement, learners may blame the wrong feature. Python's `time.perf_counter()` is designed for short-duration timing, and pygame's `Clock` can track frame timing in graphical loops. This lesson keeps the example standard-library-only so the measurement habit is clear.

| Measurement | Useful For | Risk |
|---|---|---|
| Latest frame | Seeing immediate behavior | Noisy by itself |
| Rolling average | Tracking recent trend | Can hide spikes |
| Worst frame | Finding hitches | Needs enough samples |
| Missed budget count | Regression checks | Depends on machine variability |

## 📚 Concept Walkthrough

`time.perf_counter()` returns a performance-counter value. The absolute number is not meaningful; the difference between two calls is the useful duration. A rolling meter stores only recent samples so the debug display does not grow forever.

## 💻 Code Example

```python
from collections import deque
from dataclasses import dataclass
from time import perf_counter


@dataclass(frozen=True)
class MeterSnapshot:
    sample_count: int
    average_ms: float
    worst_ms: float
    estimated_fps: float


class FrameMeter:
    def __init__(self, max_samples: int = 120) -> None:
        if max_samples <= 0:
            raise ValueError("max_samples must be positive")
        self._samples_ms: deque[float] = deque(maxlen=max_samples)

    def record(self, elapsed_seconds: float) -> None:
        if elapsed_seconds < 0:
            raise ValueError("elapsed_seconds cannot be negative")
        self._samples_ms.append(elapsed_seconds * 1000.0)

    def snapshot(self) -> MeterSnapshot:
        if not self._samples_ms:
            return MeterSnapshot(0, 0.0, 0.0, 0.0)
        average_ms = sum(self._samples_ms) / len(self._samples_ms)
        fps = 1000.0 / average_ms if average_ms else 0.0
        return MeterSnapshot(
            sample_count=len(self._samples_ms),
            average_ms=round(average_ms, 2),
            worst_ms=round(max(self._samples_ms), 2),
            estimated_fps=round(fps, 1),
        )


def measured_call(work) -> float:
    start = perf_counter()
    work()
    return perf_counter() - start


def fake_frame_work() -> None:
    total = 0
    for number in range(5000):
        total += number % 7
    if total < 0:
        raise RuntimeError("unreachable guard")


if __name__ == "__main__":
    meter = FrameMeter(max_samples=20)
    for _ in range(10):
        meter.record(measured_call(fake_frame_work))
    print(meter.snapshot())
```

The `FrameMeter` stores durations, not private file paths or user data. If you later write performance reports, save summaries instead of raw machine-specific traces unless you have a clear reason.

## ⚠️ Common Mistakes

- Using `time.time()` for tiny performance measurements.
- Logging every frame forever and creating a new performance problem.
- Treating one sample as proof.
- Printing absolute local paths in shared reports.
- Updating debug text with heavy formatting every frame.

## 💡 Reminder

Measure enough recent frames to see a pattern, but keep the meter bounded.

## 🧼 Clean-Code Lens

- Wrap measurement in a small helper.
- Store seconds internally or milliseconds consistently; do not mix units silently.
- Keep debug metrics optional.
- Avoid writing per-frame logs to disk.
- Redact or omit machine-specific paths from reports.

## 🧪 Practice Tasks

1. Add a `missed_budget_count(target_fps)` method.
2. Change the meter to keep 60 samples and explain the tradeoff.
3. Add a small text renderer function that formats a `MeterSnapshot`.
4. Compare two fake workloads and report which is slower.
5. Explain why raw per-frame logs should not be shared casually.

## ✅ Knowledge Check

1. Why is `perf_counter()` appropriate for short measurements?
2. Why does the example subtract two clock readings?
3. What does `deque(maxlen=...)` protect against?
4. Why can a rolling average hide a spike?
5. What privacy issue can appear in performance reports?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  LOOK AT: high resolution, short duration
END

CHECK 2
BEGIN
  REMEMBER: only differences are meaningful
END

CHECK 3
BEGIN
  WATCH: bounded memory, recent samples
END

CHECK 4
BEGIN
  COMPARE: average, worst frame
END

CHECK 5
BEGIN
  CONSIDER: absolute paths, usernames, local project names
END
```

## 🔗 Resources

- [Official Python documentation: time.perf_counter](https://docs.python.org/3.14/library/time.html#time.perf_counter)
- [Official Python documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [pygame-ce documentation: Clock.get_fps](https://pyga.me/docs/ref/time.html#pygame.time.Clock.get_fps)

## 🧭 Takeaways

- Use `perf_counter()` for short measured durations.
- Keep frame meters bounded and simple.
- Performance reports should help debugging without leaking unnecessary local details.

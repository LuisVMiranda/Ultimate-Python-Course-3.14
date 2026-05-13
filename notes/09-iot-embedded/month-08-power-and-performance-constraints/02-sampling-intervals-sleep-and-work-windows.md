# Sampling Intervals, Sleep, and Work Windows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain sampling interval, work window, and busy waiting.
- Decide whether a simulated monitor should sample now or keep resting.
- Use monotonic time for elapsed-time decisions.
- Keep sleep behavior testable instead of depending on slow real-time tests.

## 🧠 Layman Explanation

A low-power monitor should act like a careful nurse on rounds. It checks at planned times, records what matters, and leaves the room quiet between checks. It does not stand beside the bed shaking the thermometer every millisecond.

> Key mental model: a good sampling loop spends most of its life waiting on purpose.

## 🌍 Why This Matters

Polling too often wastes battery, CPU, and storage. Polling too slowly can miss important changes. Professional IoT software makes that tradeoff explicit and avoids tight loops that burn power while doing no useful work.

| Design choice | Good habit | Risk if ignored |
|---|---|---|
| Sampling interval | Choose a meaningful cadence | Battery drain or stale data |
| Work window | Limit active processing time | Work expands until rest disappears |
| Monotonic time | Measure elapsed intervals reliably | Clock changes break scheduling |
| Fake clock | Test timing instantly | Tests become slow or flaky |

## 📚 Concept Walkthrough

Use `time.monotonic()` for elapsed timing because it is designed for measuring durations. Wall-clock timestamps are useful in reports, but they can move because of time-zone changes, clock sync, or manual edits.

## 💻 Code Example

```python
from dataclasses import dataclass
import time


@dataclass(frozen=True)
class SamplingPlan:
    interval_seconds: float
    work_window_seconds: float
    last_sample_at: float


def validate_plan(plan: SamplingPlan) -> None:
    if plan.interval_seconds <= 0:
        raise ValueError("interval_seconds must be positive")
    if plan.work_window_seconds <= 0:
        raise ValueError("work_window_seconds must be positive")
    if plan.work_window_seconds >= plan.interval_seconds:
        raise ValueError("work window should be shorter than the sampling interval")
    if plan.last_sample_at < 0:
        raise ValueError("last_sample_at cannot be negative")


def should_sample(now: float, plan: SamplingPlan) -> bool:
    validate_plan(plan)
    if now < plan.last_sample_at:
        raise ValueError("monotonic time moved backward in the simulation")
    return now - plan.last_sample_at >= plan.interval_seconds


def next_sleep_seconds(now: float, plan: SamplingPlan) -> float:
    validate_plan(plan)
    elapsed = now - plan.last_sample_at
    if elapsed >= plan.interval_seconds:
        return 0.0
    return plan.interval_seconds - elapsed


plan = SamplingPlan(interval_seconds=30.0, work_window_seconds=2.0, last_sample_at=100.0)
for now in [110.0, 129.5, 130.0]:
    print(f"now={now}: sample={should_sample(now, plan)}, sleep={next_sleep_seconds(now, plan):.1f}s")

real_now = time.monotonic()
print(f"Real monotonic clock is available for production adapters: {real_now:.2f}")
```

## ⚠️ Common Mistakes

- Writing `while True` loops without sleep or a stop condition.
- Testing timing code with long real sleeps instead of fake clocks.
- Using wall-clock time for elapsed intervals.
- Letting the active work window become longer than the sample interval.
- Ignoring what happens when a sample is late.

## 💡 Reminder

Use monotonic time for duration logic and report timestamps for human evidence.

## 🧼 Clean-Code Lens

- Keep scheduling decisions in small pure functions.
- Pass `now` into logic so tests control time.
- Keep real `time.sleep()` calls at the outer adapter boundary.
- Validate intervals before a loop starts.

## 🧪 Practice Tasks

1. Add a function that returns `"rest"`, `"sample"`, or `"late"`.
2. Add a warning when `next_sleep_seconds()` is less than one second.
3. Design a stop condition for a demo loop that runs only three samples.
4. Explain why `time.monotonic()` is better than a wall-clock timestamp for elapsed timing.

## ✅ Knowledge Check

1. What is a sampling interval?
2. Why should the work window be shorter than the sampling interval?
3. Which clock is appropriate for elapsed-time decisions?
4. Why should tests pass `now` into scheduling functions?
5. What is busy waiting?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: cadence, rest time, time.monotonic, fake-clock control, loop without useful waiting
  WATCH: mixing wall-clock reporting with elapsed-time scheduling
END

PRACTICE
BEGIN
  CONSIDER: state label, threshold warning, finite demo loop, monotonic duration
  WATCH: adding long real sleeps to tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [MicroPython documentation: time related functions](https://docs.micropython.org/en/latest/library/time.html)

## 🧭 Takeaways

- Sampling cadence is a design decision, not an accidental loop speed.
- Monotonic clocks make elapsed-time logic safer.
- Fake-clock-friendly code is easier to test and better for battery-aware design.

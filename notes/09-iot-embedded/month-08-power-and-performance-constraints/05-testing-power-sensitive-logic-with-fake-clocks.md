# Testing Power-Sensitive Logic With Fake Clocks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why timing tests should not depend on long real sleeps.
- Build a small fake clock for deterministic scheduling tests.
- Test sample decisions, late work, and low-battery pacing.
- Keep power-sensitive logic separate from hardware and real-time adapters.

## 🧠 Layman Explanation

A fake clock is a practice clock for your program. Instead of waiting a real minute to see whether the device samples again, the test moves the clock forward instantly and checks the decision.

> Key mental model: fake time lets tests inspect timing policy without wasting real time.

## 🌍 Why This Matters

Power-aware IoT code has many timing rules: sample intervals, work windows, cooldowns, retry pacing, and low-battery modes. If tests use real sleeps, they become slow and unreliable. If logic accepts a clock value, tests become fast and precise.

| Test target | Fake-clock benefit |
|---|---|
| Normal sampling | Move from 0 to interval instantly |
| Too-early sampling | Confirm rest behavior without sleeping |
| Low-battery mode | Confirm slower cadence |
| Late work | Confirm warnings when work overruns |

## 📚 Concept Walkthrough

The production adapter can call `time.monotonic()`. The core decision function should accept `now` as a value. That boundary keeps the logic pure and easy to test.

## 💻 Code Example

```python
from dataclasses import dataclass
import unittest


@dataclass
class FakeClock:
    now_seconds: float = 0.0

    def monotonic(self) -> float:
        return self.now_seconds

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("cannot move fake clock backward")
        self.now_seconds += seconds


@dataclass(frozen=True)
class MonitorState:
    last_sample_at: float
    low_battery: bool


def effective_interval_seconds(base_interval_seconds: float, low_battery: bool) -> float:
    if base_interval_seconds <= 0:
        raise ValueError("base_interval_seconds must be positive")
    if low_battery:
        return base_interval_seconds * 3
    return base_interval_seconds


def should_take_sample(now: float, state: MonitorState, base_interval_seconds: float) -> bool:
    if now < state.last_sample_at:
        raise ValueError("clock moved backward")
    interval = effective_interval_seconds(base_interval_seconds, state.low_battery)
    return now - state.last_sample_at >= interval


class PowerTimingTests(unittest.TestCase):
    def test_waits_before_interval(self) -> None:
        clock = FakeClock()
        state = MonitorState(last_sample_at=0.0, low_battery=False)
        clock.advance(9.0)
        self.assertFalse(should_take_sample(clock.monotonic(), state, 10.0))

    def test_samples_at_interval(self) -> None:
        clock = FakeClock()
        state = MonitorState(last_sample_at=0.0, low_battery=False)
        clock.advance(10.0)
        self.assertTrue(should_take_sample(clock.monotonic(), state, 10.0))

    def test_low_battery_slows_sampling(self) -> None:
        clock = FakeClock()
        state = MonitorState(last_sample_at=0.0, low_battery=True)
        clock.advance(20.0)
        self.assertFalse(should_take_sample(clock.monotonic(), state, 10.0))
        clock.advance(10.0)
        self.assertTrue(should_take_sample(clock.monotonic(), state, 10.0))


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Using `time.sleep(60)` in unit tests.
- Hiding the clock call inside the decision function.
- Testing only the exact interval and not the too-early case.
- Forgetting low-battery mode changes scheduling.
- Letting fake time move backward without raising an error.

## 💡 Reminder

Inject time into core logic; call the real clock only at the edge.

## 🧼 Clean-Code Lens

- Keep fake-clock classes tiny.
- Test early, exact, and delayed decisions.
- Keep low-battery behavior explicit in state.
- Avoid shared mutable global clocks.

## 🧪 Practice Tasks

1. Add a test for negative fake-clock advance.
2. Add a `work_started_at` field and detect overrun.
3. Add a high-temperature state that samples faster than normal.
4. Explain why real sleeps may still appear in a small outer integration demo but not in unit tests.

## ✅ Knowledge Check

1. What does the fake clock replace in tests?
2. Why does `should_take_sample()` receive `now` as an argument?
3. How does low-battery mode change the interval?
4. Why should fake time reject moving backward?
5. What timing cases should a useful test set cover?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: real monotonic clock, dependency injection, interval multiplier, impossible elapsed time, early/exact/low-battery
  WATCH: adding long sleeps to unit tests
END

PRACTICE
BEGIN
  CONSIDER: ValueError, work window, faster interval branch, adapter boundary
  WATCH: mixing real hardware or real network behavior into timing tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)

## 🧭 Takeaways

- Fake clocks make power-sensitive timing tests fast and deterministic.
- Core timing logic should receive time instead of fetching it directly.
- Low-battery behavior deserves explicit tests.

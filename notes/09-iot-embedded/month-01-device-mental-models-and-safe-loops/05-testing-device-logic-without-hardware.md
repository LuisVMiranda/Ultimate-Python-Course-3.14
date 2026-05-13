# Testing Device Logic Without Hardware

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test sensor validation and alert rules without a physical device.
- Replace real waiting with a fake sleeper in tests.
- Use deterministic fake readers for repeatable behavior.
- Identify which parts of IoT code need hardware tests later.

## 🧠 Layman Explanation

You do not need a real thermometer to test every rule about temperature. You can hand the program controlled readings and check whether it makes the right decisions. Hardware tests still matter, but they should not be the only tests.

> Key mental model: test the rules with fake inputs before testing the device with real wires.

## 🌍 Why This Matters

Professional teams run many tests on laptops or CI servers where no sensor is attached. This catches logic mistakes quickly. Later, a smaller set of hardware tests confirms the real adapter, wiring, permissions, and timing.

| Test type | Uses hardware? | What it proves |
|---|---|---|
| Unit test | No | Validation, alerts, loop behavior |
| Integration test | Maybe | Adapter and file boundaries |
| Hardware smoke test | Yes | Device can read at least one sample |
| Field test | Yes | Behavior survives the real environment |

## 📚 Concept Walkthrough

The trick is dependency injection: pass in the thing that reads values and the thing that sleeps. In production, those functions talk to time and hardware. In tests, they are simple fake functions.

Good beginner tests ask:

- Does invalid data stay invalid?
- Does alert logic ignore invalid readings?
- Does the loop collect the expected number of samples?
- Does the fake sleeper receive the expected delays?

## 💻 Code Example

```python
import unittest
from collections.abc import Callable


def alert_status(value: float, low: float = 5.0, high: float = 30.0) -> str:
    if value < -40 or value > 85:
        return "invalid"
    if value <= low:
        return "cold-alert"
    if value >= high:
        return "hot-alert"
    return "ok"


def collect_statuses(
    read_value: Callable[[], float],
    samples: int,
    delay_seconds: float,
    sleeper: Callable[[float], None],
) -> list[str]:
    if samples < 1:
        raise ValueError("samples must be at least 1")
    statuses: list[str] = []
    for index in range(samples):
        statuses.append(alert_status(read_value()))
        if index < samples - 1:
            sleeper(delay_seconds)
    return statuses


class FakeReader:
    def __init__(self, values: list[float]) -> None:
        self._values = values
        self._index = 0

    def __call__(self) -> float:
        value = self._values[self._index]
        self._index += 1
        return value


class FakeSleeper:
    def __init__(self) -> None:
        self.delays: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.delays.append(seconds)


class DeviceLogicTests(unittest.TestCase):
    def test_alert_statuses_are_named(self) -> None:
        self.assertEqual(alert_status(2.0), "cold-alert")
        self.assertEqual(alert_status(22.0), "ok")
        self.assertEqual(alert_status(33.0), "hot-alert")
        self.assertEqual(alert_status(100.0), "invalid")

    def test_loop_uses_fake_reader_and_sleeper(self) -> None:
        reader = FakeReader([22.0, 31.0, 4.0])
        sleeper = FakeSleeper()

        statuses = collect_statuses(reader, samples=3, delay_seconds=0.5, sleeper=sleeper)

        self.assertEqual(statuses, ["ok", "hot-alert", "cold-alert"])
        self.assertEqual(sleeper.delays, [0.5, 0.5])


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only the happy path.
- Using real `sleep()` in fast unit tests.
- Making tests depend on random readings.
- Treating fake-reader tests as a substitute for hardware safety checks.
- Hiding validation inside the logger where it is harder to test.

## 💡 Reminder

Fake tests prove your rules; hardware tests prove your connection to the physical device.

## 🧼 Clean-Code Lens

- Keep alert rules as plain functions.
- Use small fake classes when they make test behavior obvious.
- Assert both outputs and important side effects such as sleep calls.
- Avoid real waiting in unit tests.
- Document what still needs hardware verification later.

## 🧪 Practice Tasks

1. Add a test for `samples=0`.
2. Add a fake reader that raises an exception and decide how the loop should respond.
3. Add humidity alert statuses and tests.
4. Write a short hardware smoke-test checklist without code.

## ✅ Knowledge Check

1. What does dependency injection mean in this lesson?
2. Why should unit tests avoid real sleeping?
3. What does the fake reader control?
4. What does a hardware smoke test prove that fake tests cannot?
5. Why are named statuses easier to test than printed messages?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: pass reader, pass sleeper, replace real dependency
END

CHECK 2
BEGIN
  CONSIDER: speed, repeatability, CI
END

CHECK 3
BEGIN
  CONSIDER: input sequence, deterministic alerts
END

CHECK 4
BEGIN
  CONSIDER: wiring, permissions, driver, physical read
END

CHECK 5
BEGIN
  CONSIDER: exact strings, logs, decisions, assertions
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: collections.abc](https://docs.python.org/3.14/library/collections.abc.html)
- [Python 3.14 tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Most device decision logic can be tested without hardware.
- Fake readers and sleepers keep tests fast and deterministic.
- Hardware tests still matter, but they should be focused and safer.

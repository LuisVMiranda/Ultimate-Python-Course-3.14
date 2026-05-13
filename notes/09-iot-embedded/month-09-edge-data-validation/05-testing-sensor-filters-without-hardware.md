# Testing Sensor Filters Without Hardware

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test sensor validation logic with simulated messages.
- Use `unittest` to cover accepted, rejected, and anomalous readings.
- Check report privacy without connecting to real devices.
- Explain why hardware-free tests are not the same as hardware approval.

## 🧠 Layman Explanation

Hardware-free tests are rehearsals. They let you prove the software rules before the device is plugged in. The rehearsal does not prove the real stage is safe, but it catches many script problems early.

> Key mental model: test the decision logic before you test the physical device.

## 🌍 Why This Matters

Professional IoT teams do not wait for every test to run on a bench full of boards. They isolate the logic that can be tested anywhere: parsing, validation, filtering, reporting, retry policy, and privacy rules. Hardware tests still matter, but they should not be the first time the code is checked.

| Test target | Hardware needed? | Example assertion |
|---|---|---|
| Schema validation | No | Missing keys are rejected |
| Range checks | No | Humidity above 100 fails |
| Rolling baseline | No | Sudden jump is anomalous |
| Report privacy | No | Secret-like text is absent |
| Electrical behavior | Yes | Real wiring stays safe |

## 📚 Concept Walkthrough

The example below keeps a tiny filter and tests it with fixed inputs. The tests are deterministic because they use hardcoded messages, not live sensors, real clocks, network brokers, serial ports, or shell commands.

## 💻 Code Example

```python
import unittest
from collections import deque
from dataclasses import dataclass, field
from statistics import fmean
from typing import Any


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class FilterDecision:
    status: str
    reason: str


@dataclass
class TemperatureFilter:
    values: deque[float] = field(default_factory=lambda: deque(maxlen=4))

    def normalize(self, message: dict[str, Any]) -> SensorReading:
        required = {"sensor_kind", "value", "unit", "sampled_at"}
        missing = required.difference(message)
        if missing:
            raise ValueError(f"missing keys: {sorted(missing)}")
        if str(message["sensor_kind"]).lower() != "temperature":
            raise ValueError("only temperature messages are supported in this lesson")
        unit = str(message["unit"]).lower()
        value = float(message["value"])
        if unit == "fahrenheit":
            value = (value - 32.0) * 5.0 / 9.0
            unit = "celsius"
        if unit != "celsius":
            raise ValueError("temperature unit must be celsius or fahrenheit")
        return SensorReading("temperature", value, unit, float(message["sampled_at"]))

    def classify(self, reading: SensorReading) -> FilterDecision:
        if not -40.0 <= reading.value <= 85.0:
            return FilterDecision("rejected", "outside physical teaching range")
        if len(self.values) >= 3 and abs(reading.value - fmean(self.values)) > 5.0:
            return FilterDecision("anomalous", "outside local baseline")
        self.values.append(reading.value)
        return FilterDecision("accepted", "fits current filter")


class TemperatureFilterTests(unittest.TestCase):
    def test_accepts_normal_message(self) -> None:
        filter_ = TemperatureFilter()
        reading = filter_.normalize({"sensor_kind": "temperature", "value": 22.0, "unit": "celsius", "sampled_at": 1})
        decision = filter_.classify(reading)
        self.assertEqual(decision.status, "accepted")

    def test_converts_fahrenheit(self) -> None:
        filter_ = TemperatureFilter()
        reading = filter_.normalize({"sensor_kind": "temperature", "value": 68.0, "unit": "fahrenheit", "sampled_at": 1})
        self.assertAlmostEqual(reading.value, 20.0)

    def test_rejects_missing_keys(self) -> None:
        filter_ = TemperatureFilter()
        with self.assertRaises(ValueError):
            filter_.normalize({"sensor_kind": "temperature", "value": 22.0})

    def test_rejects_impossible_temperature(self) -> None:
        filter_ = TemperatureFilter()
        decision = filter_.classify(SensorReading("temperature", 200.0, "celsius", 1))
        self.assertEqual(decision.status, "rejected")

    def test_detects_jump_after_warmup(self) -> None:
        filter_ = TemperatureFilter()
        for value in [20.0, 20.5, 21.0]:
            filter_.classify(SensorReading("temperature", value, "celsius", value))
        decision = filter_.classify(SensorReading("temperature", 34.0, "celsius", 4))
        self.assertEqual(decision.status, "anomalous")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only the happy path.
- Letting tests depend on real time, live hardware, or network services.
- Forgetting boundary values such as exactly `-40` or `85`.
- Claiming that passing logic tests proves physical wiring is safe.

## 💡 Reminder

Hardware-free tests prove software decisions, not electrical safety.

## 🧼 Clean-Code Lens

- Keep fake input small and explicit.
- Test one behavior per test method.
- Use deterministic values instead of random data for beginner tests.
- Keep hardware adapters outside the core filter.

## 🧪 Practice Tasks

1. Add tests for exactly `-40.0` and `85.0`.
2. Add a test for an unsupported unit.
3. Add a test proving anomalous values are not added to the baseline.
4. List three checks that still require real hardware review.

## ✅ Knowledge Check

1. Why are simulated messages useful for tests?
2. What does `assertRaises` check in this lesson?
3. Why does the anomaly test warm up the baseline first?
4. What kind of behavior cannot be approved by these tests?
5. Why should tests avoid live network or serial ports by default?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: deterministic input, expected exception, baseline history, electrical and physical behavior, repeatability
  WATCH: confusing logic tests with deployment approval
END

PRACTICE
BEGIN
  CONSIDER: boundary assertions, unit error, baseline length, wiring and calibration checklist
  WATCH: adding real hardware dependencies
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: statistics.fmean](https://docs.python.org/3.14/library/statistics.html#statistics.fmean)

## 🧭 Takeaways

- Most filter logic can be tested without hardware.
- Deterministic tests make validation rules easier to trust.
- Hardware approval still needs a separate physical review.

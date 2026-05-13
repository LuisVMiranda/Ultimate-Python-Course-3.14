# Testing Analog Sensor Logic Without Hardware

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test analog conversion and classification without a board.
- Use deterministic fake samples instead of real sensor input.
- Verify edge cases around ADC limits and thresholds.
- Explain what tests prove and what they do not prove.

## 🧠 Layman Explanation

Testing without hardware is like rehearsing a play before entering the actual theater. You can prove the lines, timing, and blocking. You still need a final stage check before opening night.

> Key mental model: simulated tests prove software rules, not physical wiring.

## 🌍 Why This Matters

Professional device teams often test business logic, conversion logic, and safety decisions on normal computers. Hardware is slower to set up, harder to reproduce, and easier to damage. Good tests make the software side dependable before hardware-specific checks begin.

| Test target | Hardware needed? | Why it matters |
|---|---:|---|
| ADC range validation | No | Prevents impossible counts |
| Voltage conversion | No | Confirms formula assumptions |
| Threshold classification | No | Prevents false alert logic |
| Real sensor timing | Yes later | Confirms board and wiring behavior |

## 📚 Concept Walkthrough

The key is dependency separation. Instead of reading a board inside every function, pass in values or use a small fake reader. Your tests can then cover edge cases quickly and repeatably.

`unittest` is enough for these early lessons. The goal is not fancy tooling. The goal is confidence in the rules.

## 💻 Code Example

```python
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class AnalogSample:
    raw_count: int
    adc_bits: int = 10
    reference_voltage: float = 3.3


def count_to_voltage(sample: AnalogSample) -> float:
    maximum = (2**sample.adc_bits) - 1
    if not 0 <= sample.raw_count <= maximum:
        raise ValueError("raw_count is outside the ADC range")
    return (sample.raw_count / maximum) * sample.reference_voltage


def voltage_to_celsius(voltage: float) -> float:
    return (voltage - 0.5) / 0.01


def classify(celsius: float) -> str:
    if celsius < -40 or celsius > 85:
        return "invalid"
    if celsius <= 5:
        return "cold-alert"
    if celsius >= 30:
        return "hot-alert"
    return "ok"


class AnalogLogicTests(unittest.TestCase):
    def test_zero_count_converts_to_zero_volts(self) -> None:
        self.assertEqual(count_to_voltage(AnalogSample(0)), 0.0)

    def test_count_above_range_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            count_to_voltage(AnalogSample(1024))

    def test_known_voltage_converts_to_temperature(self) -> None:
        self.assertAlmostEqual(voltage_to_celsius(0.75), 25.0)

    def test_threshold_classification(self) -> None:
        self.assertEqual(classify(4.0), "cold-alert")
        self.assertEqual(classify(22.0), "ok")
        self.assertEqual(classify(31.0), "hot-alert")
        self.assertEqual(classify(120.0), "invalid")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only the happy path and skipping ADC boundaries.
- Using `sleep()` in unit tests when fake values would work.
- Mixing real board imports into logic modules.
- Treating tests as proof that wiring is correct.
- Forgetting floating-point comparisons may need `assertAlmostEqual`.

## 💡 Reminder

Computer-only tests are valuable because they are fast and repeatable, but hardware still needs a separate safety check.

## 🧼 Clean-Code Lens

- Keep formulas in functions that accept plain values.
- Test the lowest and highest valid ADC counts.
- Test impossible counts and threshold edges.
- Use `assertAlmostEqual` for floating-point calculations.
- Keep hardware adapters thin and outside these tests.

## 🧪 Practice Tasks

1. Add a test for the highest valid 10-bit count.
2. Add a test for a negative raw count.
3. Add a test for exactly `30.0` Celsius.
4. Add a fake sample list and test every sample in a loop.
5. Write a hardware test checklist that is separate from unit tests.

## ✅ Knowledge Check

1. What does a simulated unit test prove?
2. What does a simulated unit test not prove?
3. Why should board imports stay outside conversion functions?
4. Why does the example use `assertAlmostEqual`?
5. Which edge cases belong in ADC tests?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: formula, validation, classification behavior
END

CHECK 2
BEGIN
  CONSIDER: wiring, voltage, actual board timing
END

CHECK 3
BEGIN
  CONSIDER: portability, testability, separation
END

CHECK 4
BEGIN
  CONSIDER: floating-point precision
END

CHECK 5
BEGIN
  CONSIDER: zero, maximum, below range, above range
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: floating-point arithmetic](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Analog sensor rules can be tested without hardware.
- Edge cases matter more than perfect demo output.
- Passing software tests does not remove the need for hardware safety review.


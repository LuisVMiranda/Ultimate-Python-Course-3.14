# Converting Raw Counts to Voltage and Temperature

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Convert a validated ADC count into a voltage.
- Convert voltage into a simple temperature estimate.
- Keep conversion formulas small and testable.
- Explain why formulas need documented assumptions.

## 🧠 Layman Explanation

Raw ADC counts are like marks on a ruler. A count of `512` does not mean much until you know the ruler's full length. If the ADC range is `0` to `1023` and the reference voltage is `3.3`, then the count can be converted into a share of that voltage range.

> Key mental model: conversion is translation, and translation needs the source scale and the target unit.

## 🌍 Why This Matters

IoT systems often report friendly units such as Celsius, volts, lux, or percent. The device may only provide counts. A professional program keeps formulas visible so a reviewer can check board voltage, ADC resolution, sensor calibration, and unit assumptions.

| Step | Question | Example |
|---|---|---|
| Validate | Is the count possible? | `0 <= raw <= 1023` |
| Normalize | What share of the range is it? | `raw / max_count` |
| Voltage | What voltage does that share mean? | `share * 3.3` |
| Temperature | What physical value does voltage imply? | simple linear model |

## 📚 Concept Walkthrough

This lesson uses a simplified linear temperature sensor model:

- `0.5` volts means `0` degrees Celsius.
- Every additional `0.01` volt means `1` more degree Celsius.

Real sensors vary, so always check the actual sensor documentation later. For now, this model is enough to practice clean conversion code.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class AnalogSample:
    raw_count: int
    adc_bits: int = 10
    reference_voltage: float = 3.3


def max_count(adc_bits: int) -> int:
    if adc_bits < 1:
        raise ValueError("adc_bits must be positive")
    return (2**adc_bits) - 1


def count_to_voltage(sample: AnalogSample) -> float:
    maximum = max_count(sample.adc_bits)
    if not 0 <= sample.raw_count <= maximum:
        raise ValueError("raw_count is outside the ADC range")
    if sample.reference_voltage <= 0:
        raise ValueError("reference_voltage must be positive")
    return round((sample.raw_count / maximum) * sample.reference_voltage, 4)


def voltage_to_celsius(voltage: float) -> float:
    if voltage < 0:
        raise ValueError("voltage cannot be negative")
    return round((voltage - 0.5) / 0.01, 2)


for raw in [155, 217, 279]:
    sample = AnalogSample(raw_count=raw)
    voltage = count_to_voltage(sample)
    print(raw, voltage, voltage_to_celsius(voltage))
```

## ⚠️ Common Mistakes

- Hard-coding `1023` everywhere instead of deriving it from ADC bits.
- Forgetting that reference voltage changes the conversion result.
- Rounding too early in a long calculation chain.
- Using a simple training formula as if it matched every real sensor.
- Accepting negative voltage values without investigation.

## 💡 Reminder

A conversion formula is an engineering assumption. Write it plainly enough that another person can challenge it.

## 🧼 Clean-Code Lens

- Keep `count_to_voltage` separate from `voltage_to_celsius`.
- Validate inputs before arithmetic.
- Name the reference voltage explicitly.
- Use small functions that can be tested without hardware.
- Keep units in function names or data structures.

## 🧪 Practice Tasks

1. Change the reference voltage to `5.0` and compare the output.
2. Add a test case for `raw_count=0`.
3. Add a test case that confirms `raw_count=1024` raises `ValueError`.
4. Write a sentence explaining the simplified temperature formula.
5. Add a function that converts Celsius to Fahrenheit after validation.

## ✅ Knowledge Check

1. Why does the conversion need `adc_bits`?
2. Why does the conversion need `reference_voltage`?
3. What assumption does `voltage_to_celsius` make?
4. Why should conversion functions raise errors for impossible values?
5. Why should units appear in names or documentation?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: maximum ADC count
END

CHECK 2
BEGIN
  CONSIDER: voltage scale, board assumption
END

CHECK 3
BEGIN
  CONSIDER: linear sensor, 0.5V baseline, 0.01V per degree
END

CHECK 4
BEGIN
  CONSIDER: stop bad data before alerts or logs
END

CHECK 5
BEGIN
  CONSIDER: reviewability, fewer unit mistakes
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: floating-point arithmetic](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [MicroPython documentation: ADC](https://docs.micropython.org/en/latest/library/machine.ADC.html)

## 🧭 Takeaways

- Raw counts become useful only after scale and unit conversion.
- Conversion formulas should make assumptions visible.
- Small conversion functions are easier to test and safer to reuse.


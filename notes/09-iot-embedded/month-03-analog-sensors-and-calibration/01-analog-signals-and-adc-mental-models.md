# Analog Signals and ADC Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain analog sensor readings in everyday language.
- Describe what an ADC does in a beginner-friendly way.
- Model raw analog samples with clear Python data structures.
- Identify why range checks matter before conversion.

## 🧠 Layman Explanation

A digital button is like a light switch: mostly off or on. An analog sensor is more like a volume knob: it can sit anywhere along a range. A temperature sensor, light sensor, or moisture sensor usually does not tell Python "hot" or "cold" directly. It gives a raw measurement that your program must interpret.

> Key mental model: analog code turns a measured range into a decision, so bad ranges must be caught before they become bad decisions.

## 🌍 Why This Matters

Real IoT work often starts with uncertain sensor data. A device may be wired incorrectly, powered poorly, affected by noise, placed in a bad location, or read with the wrong resolution. Professional software names those uncertainties instead of pretending every number is trustworthy.

| Concept | Plain meaning | Professional use |
|---|---|---|
| Analog signal | A value that can vary across a range | Temperature, light, pressure, battery level |
| ADC | Analog-to-digital converter | Turns an electrical level into a count |
| Resolution | How many count steps exist | 10-bit has 0-1023, 12-bit has 0-4095 |
| Validation | Rejecting impossible samples | Avoid false alerts or unsafe actions |

## 📚 Concept Walkthrough

In beginner simulations, you can represent an ADC reading as an integer count. A 10-bit ADC has 1024 possible values, from `0` through `1023`. A 12-bit ADC has 4096 possible values, from `0` through `4095`.

The important habit is to keep the raw sample separate from the meaning you eventually calculate. Raw counts are evidence. Temperature, voltage, and alerts are interpretations.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class AnalogSample:
    sample: int
    sensor_name: str
    raw_count: int
    adc_bits: int


def adc_max_count(adc_bits: int) -> int:
    if adc_bits < 1:
        raise ValueError("adc_bits must be positive")
    return (2**adc_bits) - 1


def validate_sample(sample: AnalogSample) -> str:
    max_count = adc_max_count(sample.adc_bits)
    if not sample.sensor_name:
        return "missing-sensor-name"
    if sample.raw_count < 0:
        return "below-range"
    if sample.raw_count > max_count:
        return "above-range"
    return "ok"


samples = [
    AnalogSample(1, "sim-temp-01", 210, 10),
    AnalogSample(2, "sim-temp-01", 1040, 10),
    AnalogSample(3, "sim-temp-01", -3, 10),
]

for item in samples:
    print(item.sample, validate_sample(item))
```

## ⚠️ Common Mistakes

- Assuming every sensor number is already a temperature or percentage.
- Forgetting that different boards can use different ADC resolutions.
- Treating out-of-range counts as harmless.
- Mixing the simulated reading source with conversion and alert rules.
- Logging real device serial numbers in beginner examples.

## 💡 Reminder

First ask, "Is this raw count possible for this ADC?" Only then ask what the count means.

## 🧼 Clean-Code Lens

- Use a data class for raw samples so fields have names.
- Put range validation in one small function.
- Avoid magic numbers by deriving the maximum count from `adc_bits`.
- Keep sensor names fictional and non-identifying.
- Return clear status strings that tests can assert.

## 🧪 Practice Tasks

1. Add a 12-bit sample and confirm that `4095` is valid.
2. Add a sample with an empty sensor name and explain why it should be rejected.
3. Write a small table comparing 8-bit, 10-bit, and 12-bit maximum counts.
4. Modify the example so each status is counted in a dictionary.
5. Explain why validation should happen before voltage conversion.

## ✅ Knowledge Check

1. Why is an analog sensor different from a digital button?
2. What does ADC resolution control?
3. Why is `1024` invalid for a 10-bit ADC count?
4. Which part of the example should stay separate from future hardware access?
5. Why are fictional sensor names safer in beginner reports?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: range, not only on/off
END

CHECK 2
BEGIN
  CONSIDER: bit count, maximum raw count
END

CHECK 3
BEGIN
  CONSIDER: 10-bit range is 0 through 1023
END

CHECK 4
BEGIN
  CONSIDER: validation and interpretation logic
END

CHECK 5
BEGIN
  CONSIDER: privacy, no real device identifiers
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [MicroPython documentation: ADC](https://docs.micropython.org/en/latest/library/machine.ADC.html)

## 🧭 Takeaways

- Analog readings are ranges that need interpretation.
- ADC resolution defines the valid raw-count range.
- Validation belongs before conversion, alerts, logging, or actuator decisions.


# Edge Validation Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain edge data validation in plain language.
- Separate invalid sensor data from suspicious sensor data.
- Write a small validator for simulated readings.
- Describe why validation belongs before storage, alerts, and automation.

## 🧠 Layman Explanation

Edge validation is like checking a delivery before signing for it. If a box says "temperature: banana" or "battery: 900 volts," you do not file it away and hope someone notices later. You stop it near the source, record why it failed, and keep the rest of the system cleaner.

> Key mental model: validate near the device so bad data does not become trusted data.

## 🌍 Why This Matters

Real IoT systems are noisy. Sensors can be unplugged, miscalibrated, damp, overheated, underpowered, or simply misread by software. Professional systems need defensive checks before a reading reaches dashboards, alerts, billing, research records, or actuator decisions.

| Data state | Meaning | Example action |
|---|---|---|
| Accepted | The reading fits the expected contract | Store or forward it |
| Suspicious | The reading is possible but unusual | Keep it, flag it, ask for confirmation |
| Rejected | The reading breaks the contract | Do not treat it as valid telemetry |
| Missing | Required data is absent | Request a retry or mark the sample incomplete |

## 📚 Concept Walkthrough

Edge validation usually answers three questions:

1. Does the message have the required shape?
2. Are the values in the possible physical range?
3. Is the value unusual compared with recent local behavior?

The first two questions are contract checks. The third question is anomaly detection. Keep them separate because a broken contract is not the same as a surprising but possible reading.

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import StrEnum


class ReadingStatus(StrEnum):
    ACCEPTED = "accepted"
    SUSPICIOUS = "suspicious"
    REJECTED = "rejected"


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class ValidationResult:
    status: ReadingStatus
    reason: str


RANGES: dict[tuple[str, str], tuple[float, float]] = {
    ("temperature", "celsius"): (-40.0, 85.0),
    ("humidity", "percent"): (0.0, 100.0),
    ("battery", "volt"): (0.0, 5.5),
}


def validate_basic_contract(reading: SensorReading) -> ValidationResult:
    if not reading.sensor_kind or not reading.unit:
        return ValidationResult(ReadingStatus.REJECTED, "sensor kind and unit are required")
    if reading.sampled_at < 0:
        return ValidationResult(ReadingStatus.REJECTED, "sample time cannot be negative")

    allowed_range = RANGES.get((reading.sensor_kind, reading.unit))
    if allowed_range is None:
        return ValidationResult(ReadingStatus.REJECTED, "unsupported sensor kind or unit")

    low, high = allowed_range
    if not low <= reading.value <= high:
        return ValidationResult(ReadingStatus.REJECTED, "value outside the possible range")

    if reading.sensor_kind == "temperature" and reading.value >= 70.0:
        return ValidationResult(ReadingStatus.SUSPICIOUS, "temperature is possible but high")

    return ValidationResult(ReadingStatus.ACCEPTED, "reading fits the basic contract")


def demo() -> None:
    readings = [
        SensorReading("temperature", 22.4, "celsius", 10.0),
        SensorReading("temperature", 900.0, "celsius", 11.0),
        SensorReading("humidity", 96.0, "percent", 12.0),
        SensorReading("temperature", 72.0, "celsius", 13.0),
    ]
    for reading in readings:
        result = validate_basic_contract(reading)
        print(f"{reading.sensor_kind}={reading.value} {reading.unit}: {result.status} ({result.reason})")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Treating every unusual value as broken.
- Treating every possible value as safe to automate from.
- Mixing parsing, validation, alerting, and reporting into one large function.
- Logging exact device names, locations, or network details while debugging data problems.

## 💡 Reminder

Invalid means the reading breaks the contract; suspicious means the reading deserves extra attention.

## 🧼 Clean-Code Lens

- Use named status values instead of magic strings.
- Keep physical ranges in one visible table or constant.
- Return reasons that help operators debug without leaking secrets.
- Keep validation pure so it is easy to test.

## 🧪 Practice Tasks

1. Add a `pressure` reading with a realistic teaching range.
2. Add a suspicious humidity rule for values above 95 percent.
3. Change the demo so it counts accepted, suspicious, and rejected readings.
4. Write down one example where a suspicious value should not trigger an actuator.

## ✅ Knowledge Check

1. What is the main purpose of edge validation?
2. Why is a rejected reading different from a suspicious reading?
3. Which part of the code stores the allowed physical ranges?
4. Why should validation avoid real device identifiers in error text?
5. What should happen before suspicious readings drive automation?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: source-side checks, invalid versus unusual, RANGES, privacy-safe reasons, human or policy review
  WATCH: assuming possible means safe
END

PRACTICE
BEGIN
  CONSIDER: new range tuple, threshold rule, status counters, actuator safety
  WATCH: adding live hardware behavior in a validation-only lesson
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Edge validation protects the rest of the system from bad source data.
- Invalid, suspicious, and accepted readings should be classified differently.
- Pure validators are easier to test, review, and reuse with future hardware adapters.

# Sensor Readings, Validation, and Calibration

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Validate whether a sensor reading is believable before using it.
- Explain calibration in everyday language.
- Apply a simple offset correction without hiding the raw value.
- Return clear status values instead of crashing on every strange reading.

## 🧠 Layman Explanation

A sensor can be wrong in boring ways. It might be a little high, a little low, disconnected, or reporting a number outside anything physically reasonable. Validation asks, "Can I trust this enough to keep it?" Calibration asks, "Do I know a small correction that makes this sensor closer to reality?"

> Key mental model: validate before you believe, calibrate without erasing the original.

## 🌍 Why This Matters

Professional IoT systems often feed dashboards, alarms, maintenance decisions, and reports. Bad readings can create false alerts, hide real problems, or waste time. A clean program keeps raw readings, corrected readings, and validation status easy to inspect.

| Concern | Beginner mistake | Better habit |
|---|---|---|
| Range | Accept every number | Set realistic min and max values |
| Unit | Assume the unit | Store unit with the value |
| Calibration | Overwrite raw data | Keep raw and corrected values |
| Status | Use only `True` or `False` | Name why a reading is rejected |

## 📚 Concept Walkthrough

Calibration is not magic. A simple example is an offset: if a test thermometer says the real room is `22.0 C` and your sensor reads `23.2 C`, the sensor appears to be `1.2 C` too high. You can subtract `1.2` from future readings, while still keeping the raw value for auditing.

This lesson uses simple range validation because it is easy to understand. Later months can add rolling averages, anomaly filters, and device-specific rules.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class RawReading:
    sensor_id: str
    value: float
    unit: str


@dataclass(frozen=True)
class ValidatedReading:
    sensor_id: str
    raw_value: float
    corrected_value: float
    unit: str
    status: str


def validate_temperature(reading: RawReading, offset: float = 0.0) -> ValidatedReading:
    if reading.unit != "C":
        return ValidatedReading(reading.sensor_id, reading.value, reading.value, reading.unit, "unsupported-unit")

    corrected = reading.value + offset
    if reading.value < -40 or reading.value > 85:
        status = "raw-out-of-range"
    elif corrected < -40 or corrected > 85:
        status = "corrected-out-of-range"
    else:
        status = "ok"

    return ValidatedReading(
        sensor_id=reading.sensor_id,
        raw_value=reading.value,
        corrected_value=round(corrected, 2),
        unit=reading.unit,
        status=status,
    )


def should_alert(reading: ValidatedReading, hot_limit: float = 30.0) -> bool:
    return reading.status == "ok" and reading.corrected_value >= hot_limit


def main() -> None:
    samples = [
        RawReading("sim-temp-01", 23.2, "C"),
        RawReading("sim-temp-01", 92.0, "C"),
        RawReading("sim-temp-02", 75.0, "F"),
    ]
    for sample in samples:
        checked = validate_temperature(sample, offset=-1.2)
        print(checked, "alert:", should_alert(checked))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating calibration as permission to accept impossible raw values.
- Dropping the raw value after calculating a corrected value.
- Mixing Celsius and Fahrenheit without naming the unit.
- Raising an exception for every invalid sensor value when a status record would be easier to log.
- Using alert rules on readings whose status is not `"ok"`.

## 💡 Reminder

A corrected value is useful, but the raw value explains what the device actually reported.

## 🧼 Clean-Code Lens

- Use named status strings that can appear in logs and tests.
- Keep validation separate from alert decisions.
- Round corrected values only at boundaries where humans or files need them.
- Avoid magic limits hidden inside long functions.
- Keep calibration values documented and easy to change.

## 🧪 Practice Tasks

1. Add humidity validation with a believable range of `0` to `100`.
2. Add a `"low-temperature"` alert rule below `5 C`.
3. Modify the code so hot and cold limits are passed as settings.
4. Explain why invalid readings should still be logged in some systems.

## ✅ Knowledge Check

1. What is the difference between validation and calibration?
2. Why does the example keep both raw and corrected values?
3. Why does `should_alert()` check the status first?
4. What problem can unit confusion cause?
5. When might a status record be better than raising an exception?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: believable range vs correction offset
END

CHECK 2
BEGIN
  CONSIDER: audit, debugging, device behavior
END

CHECK 3
BEGIN
  CONSIDER: avoid alerts from invalid data
END

CHECK 4
BEGIN
  CONSIDER: Celsius, Fahrenheit, wrong threshold
END

CHECK 5
BEGIN
  CONSIDER: logging, continued sampling, diagnosis
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: floating-point arithmetic](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [Adafruit Learn: sensor concepts and guides](https://learn.adafruit.com/)

## 🧭 Takeaways

- Sensor data should be checked before it drives logs or alerts.
- Calibration should improve interpretation without hiding raw evidence.
- Status values make device-like systems easier to debug and test.

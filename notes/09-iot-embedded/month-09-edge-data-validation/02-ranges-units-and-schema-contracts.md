# Ranges, Units, and Schema Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why sensor messages need a schema.
- Validate required fields before trusting values.
- Normalize supported units into one internal representation.
- Reject unsafe or ambiguous messages clearly.

## 🧠 Layman Explanation

A schema is a checklist for a message. It says, "A useful reading must include these fields, these fields must have the right type, and these units must mean exactly what we think they mean."

> Key mental model: a message without a contract is just text with hope attached.

## 🌍 Why This Matters

In device projects, unit mistakes can look like sensor failures. A temperature of `77` is normal in Fahrenheit but dangerous if your program assumes Celsius. A schema contract makes every message declare what it means before the system stores or forwards it.

| Contract item | Why it matters | Example |
|---|---|---|
| Required keys | Prevents half-read messages | `sensor_kind`, `value`, `unit`, `sampled_at` |
| Type checks | Prevents text from becoming math | `value` must be numeric |
| Unit rules | Prevents wrong conversion | Fahrenheit must be converted |
| Range rules | Prevents impossible data | humidity cannot be 140 percent |

## 📚 Concept Walkthrough

This lesson treats incoming messages as dictionaries because device data often arrives from JSON, serial text, MQTT payloads, or CSV rows. The validator turns untrusted dictionaries into trusted `SensorReading` objects.

The rule is simple: outside input stays untrusted until validation and normalization succeed.

## 💻 Code Example

```python
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


REQUIRED_KEYS = {"sensor_kind", "value", "unit", "sampled_at"}


def celsius_from_fahrenheit(value: float) -> float:
    return (value - 32.0) * 5.0 / 9.0


def normalize_message(message: dict[str, Any]) -> SensorReading:
    missing = REQUIRED_KEYS.difference(message)
    if missing:
        raise ValueError(f"missing required keys: {sorted(missing)}")

    sensor_kind = str(message["sensor_kind"]).strip().lower()
    unit = str(message["unit"]).strip().lower()

    try:
        value = float(message["value"])
        sampled_at = float(message["sampled_at"])
    except (TypeError, ValueError) as exc:
        raise ValueError("value and sampled_at must be numeric") from exc

    if sampled_at < 0:
        raise ValueError("sampled_at cannot be negative")

    if sensor_kind == "temperature" and unit == "fahrenheit":
        return SensorReading("temperature", celsius_from_fahrenheit(value), "celsius", sampled_at)
    if sensor_kind == "temperature" and unit == "celsius":
        return SensorReading("temperature", value, "celsius", sampled_at)
    if sensor_kind == "humidity" and unit == "percent":
        return SensorReading("humidity", value, "percent", sampled_at)
    if sensor_kind == "battery" and unit == "volt":
        return SensorReading("battery", value, "volt", sampled_at)

    raise ValueError("unsupported sensor kind or unit")


def validate_range(reading: SensorReading) -> None:
    ranges = {
        ("temperature", "celsius"): (-40.0, 85.0),
        ("humidity", "percent"): (0.0, 100.0),
        ("battery", "volt"): (0.0, 5.5),
    }
    low, high = ranges[(reading.sensor_kind, reading.unit)]
    if not low <= reading.value <= high:
        raise ValueError(f"{reading.sensor_kind} outside safe teaching range")


def demo() -> None:
    raw_messages = [
        {"sensor_kind": "temperature", "value": 72.5, "unit": "fahrenheit", "sampled_at": 1},
        {"sensor_kind": "humidity", "value": "48.2", "unit": "percent", "sampled_at": 2},
        {"sensor_kind": "battery", "value": 3.8, "unit": "volt", "sampled_at": 3},
    ]

    trusted: list[SensorReading] = []
    for message in raw_messages:
        reading = normalize_message(message)
        validate_range(reading)
        trusted.append(reading)

    for reading in trusted:
        print(reading)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Converting values before checking whether required keys exist.
- Accepting unknown units because the demo data is small.
- Using Celsius and Fahrenheit together inside business logic.
- Raising vague errors such as "bad data" instead of actionable reasons.

## 💡 Reminder

Normalize once at the boundary; keep the rest of the program working with trusted internal units.

## 🧼 Clean-Code Lens

- Keep schema validation separate from anomaly rules.
- Convert units before range checks.
- Prefer explicit supported units over guessing.
- Keep error messages useful but free of private device details.

## 🧪 Practice Tasks

1. Add a required `sequence` field and reject negative sequence numbers.
2. Add support for Kelvin input by converting it to Celsius.
3. Add a demo message that fails because the unit is unsupported.
4. Explain why a downstream dashboard should not have to guess units.

## ✅ Knowledge Check

1. What does a schema contract protect against?
2. Why does the code convert Fahrenheit to Celsius at the boundary?
3. What happens when a required key is missing?
4. Why should unknown units be rejected instead of guessed?
5. Which function checks physical teaching ranges?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: shape, types, unit meaning, missing keys, reject ambiguity, validate_range
  WATCH: trusting incoming dictionaries too early
END

PRACTICE
BEGIN
  CONSIDER: REQUIRED_KEYS, numeric sequence, Kelvin formula, unsupported unit branch
  WATCH: mixing units after normalization
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: typing](https://docs.python.org/3.14/library/typing.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Schema contracts make device messages explicit.
- Unit normalization prevents silent interpretation errors.
- Trusted internal data should be created only after validation succeeds.

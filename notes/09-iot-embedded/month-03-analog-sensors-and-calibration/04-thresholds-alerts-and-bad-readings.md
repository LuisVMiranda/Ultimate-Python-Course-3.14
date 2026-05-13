# Thresholds, Alerts, and Bad Readings

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Classify sensor values using named thresholds.
- Distinguish invalid readings from real alert conditions.
- Keep alert rules small, testable, and easy to review.
- Explain why device-like data can be privacy-sensitive.

## 🧠 Layman Explanation

A thermometer reading of `33C` might mean "hot." A reading of `999C` probably means "broken reading." Good monitoring code does not treat both as the same kind of problem.

> Key mental model: bad data needs diagnosis; valid danger needs action.

## 🌍 Why This Matters

IoT monitoring appears in greenhouses, labs, server closets, classrooms, shipping containers, and small manufacturing stations. A false alert can waste time. A missed alert can damage equipment or materials. A program should make its status labels clear enough for both developers and operators.

| Status | Meaning | Typical next step |
|---|---|---|
| `ok` | Valid and inside comfort range | Record normally |
| `cold-alert` | Valid but below low threshold | Notify or inspect |
| `hot-alert` | Valid but above high threshold | Notify or inspect |
| `invalid` | Impossible or unsupported value | Diagnose sensor path |

## 📚 Concept Walkthrough

Threshold rules should run after validation and conversion. Invalid data should not become a hot or cold alert because the physical value is not trustworthy.

For beginner projects, keep thresholds in a small data class. That makes the assumptions obvious and easy to test.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class TemperatureThresholds:
    cold_celsius: float = 5.0
    hot_celsius: float = 30.0
    valid_min_celsius: float = -40.0
    valid_max_celsius: float = 85.0


def validate_thresholds(thresholds: TemperatureThresholds) -> None:
    if thresholds.valid_min_celsius >= thresholds.valid_max_celsius:
        raise ValueError("valid minimum must be lower than valid maximum")
    if not thresholds.valid_min_celsius <= thresholds.cold_celsius < thresholds.hot_celsius <= thresholds.valid_max_celsius:
        raise ValueError("alert thresholds must fit inside the valid range")


def classify_temperature(celsius: float, thresholds: TemperatureThresholds) -> str:
    validate_thresholds(thresholds)
    if celsius < thresholds.valid_min_celsius or celsius > thresholds.valid_max_celsius:
        return "invalid"
    if celsius <= thresholds.cold_celsius:
        return "cold-alert"
    if celsius >= thresholds.hot_celsius:
        return "hot-alert"
    return "ok"


thresholds = TemperatureThresholds()
for value in [-80.0, 4.5, 22.0, 31.2, 120.0]:
    print(value, classify_temperature(value, thresholds))
```

## ⚠️ Common Mistakes

- Classifying invalid values as real hot or cold alerts.
- Hiding thresholds inside long `if` blocks.
- Letting cold and hot thresholds overlap.
- Sending alerts before the project has a clear privacy policy.
- Putting room names, exact locations, or real device IDs in public reports.

## 💡 Reminder

Invalid readings tell you to inspect the measurement path. Valid alerts tell you to inspect the environment.

## 🧼 Clean-Code Lens

- Use named threshold fields instead of unexplained literals.
- Validate threshold configuration before classifying values.
- Return stable status strings that tests and reports can use.
- Keep device-like identifiers fictional in learning artifacts.
- Separate classification from notification or file-writing code.

## 🧪 Practice Tasks

1. Create thresholds for a refrigerator monitor.
2. Add a `warm-warning` status between normal and hot.
3. Add a test that rejects overlapping thresholds.
4. Write a privacy checklist for reports from a classroom monitor.
5. Explain why an invalid reading should not trigger a fan automatically.

## ✅ Knowledge Check

1. Why should invalid data be separate from alert data?
2. Why are threshold settings better than magic numbers?
3. What can go wrong if thresholds overlap?
4. Why should notification code stay separate from classification?
5. What information should beginner reports avoid exposing?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: measurement failure versus real environment condition
END

CHECK 2
BEGIN
  CONSIDER: readability, review, testing
END

CHECK 3
BEGIN
  CONSIDER: ambiguous status, unreliable decisions
END

CHECK 4
BEGIN
  CONSIDER: testability, side effects, safety review
END

CHECK 5
BEGIN
  CONSIDER: exact location, device ID, private paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [CircuitPython documentation](https://docs.circuitpython.org/)

## 🧭 Takeaways

- Alert rules should classify only validated readings.
- Invalid readings are diagnostic signals, not normal alerts.
- Privacy and safety concerns begin even with small monitoring projects.


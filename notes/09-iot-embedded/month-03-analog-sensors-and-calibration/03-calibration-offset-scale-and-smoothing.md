# Calibration, Offset, Scale, and Smoothing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain calibration as correcting a measurement estimate.
- Apply offset and scale without changing the raw evidence.
- Smooth recent readings with a rolling average.
- Avoid hiding invalid or dangerous readings behind smoothing.

## 🧠 Layman Explanation

Calibration is like adjusting a bathroom scale after noticing it is always two pounds off. You do not erase what the scale showed. You record the raw reading, then apply a documented correction.

> Key mental model: calibration improves interpretation, but raw readings remain the evidence.

## 🌍 Why This Matters

Sensors drift. Cheap sensors vary. Boards can use different voltage references. Placement can affect measurements. Professional IoT code keeps calibration visible because future maintainers need to know whether a reading came from the sensor directly or from a corrected estimate.

| Technique | Purpose | Risk if misused |
|---|---|---|
| Offset | Add or subtract a fixed correction | Can mask a wrong sensor location |
| Scale | Multiply by a correction factor | Can exaggerate noise |
| Smoothing | Average recent values | Can delay detection of real changes |
| Raw retention | Keep original evidence | Logs grow if not bounded |

## 📚 Concept Walkthrough

A common beginner pattern is:

1. Validate the raw count.
2. Convert it to a physical value.
3. Apply calibration.
4. Smooth only valid corrected values.
5. Keep enough information to debug the decision later.

## 💻 Code Example

```python
from dataclasses import dataclass
from statistics import fmean


@dataclass(frozen=True)
class Calibration:
    offset_celsius: float = 0.0
    scale: float = 1.0


def apply_calibration(celsius: float, calibration: Calibration) -> float:
    if calibration.scale <= 0:
        raise ValueError("calibration scale must be positive")
    return round((celsius * calibration.scale) + calibration.offset_celsius, 2)


class RollingAverage:
    def __init__(self, window_size: int) -> None:
        if window_size < 1:
            raise ValueError("window_size must be at least 1")
        self.window_size = window_size
        self._values: list[float] = []

    def add(self, value: float) -> float:
        self._values.append(value)
        self._values = self._values[-self.window_size :]
        return round(fmean(self._values), 2)


calibration = Calibration(offset_celsius=-1.5, scale=1.02)
smoother = RollingAverage(window_size=3)

for raw_celsius in [23.0, 24.0, 30.0, 24.5]:
    corrected = apply_calibration(raw_celsius, calibration)
    smoothed = smoother.add(corrected)
    print(corrected, smoothed)
```

## ⚠️ Common Mistakes

- Changing the raw reading instead of storing a corrected value separately.
- Applying smoothing to invalid readings.
- Making the rolling window so large that real heat spikes are hidden.
- Using calibration numbers without documenting where they came from.
- Treating calibration as proof that the physical sensor is installed correctly.

## 💡 Reminder

Corrected values are estimates. Raw values are evidence. Keep both when the decision matters.

## 🧼 Clean-Code Lens

- Use a dedicated `Calibration` object instead of loose numbers.
- Validate calibration settings before use.
- Keep smoothing state inside a small class.
- Smooth only after validation and conversion.
- Prefer `statistics.fmean` for a clear floating-point mean.

## 🧪 Practice Tasks

1. Try an offset of `2.0` and explain how the output changes.
2. Add a test that rejects a zero calibration scale.
3. Change the rolling window to `2` and compare responsiveness.
4. Add a method that returns the current window values as a copy.
5. Write a note explaining why smoothing must not include invalid readings.

## ✅ Knowledge Check

1. What is the difference between raw and corrected values?
2. What does an offset do?
3. What does a scale do?
4. Why can smoothing be risky in monitoring systems?
5. Why should calibration values be stored or documented?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: evidence versus estimate
END

CHECK 2
BEGIN
  CONSIDER: fixed add or subtract correction
END

CHECK 3
BEGIN
  CONSIDER: multiplication correction factor
END

CHECK 4
BEGIN
  CONSIDER: delayed alerts, hidden spikes
END

CHECK 5
BEGIN
  CONSIDER: auditability, repeatability, maintenance
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: statistics](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [CircuitPython documentation](https://docs.circuitpython.org/)

## 🧭 Takeaways

- Calibration should be explicit and reviewable.
- Smoothing helps reduce noise but can hide fast changes.
- Keep validation, calibration, and smoothing as separate steps.


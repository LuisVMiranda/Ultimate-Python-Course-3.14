# Rolling Windows, Baselines, and Anomaly Rules

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain rolling-window anomaly detection in beginner-friendly language.
- Keep recent sensor values bounded with `collections.deque`.
- Compare a new reading against a local baseline.
- Avoid treating early startup readings as confident anomalies.

## 🧠 Layman Explanation

A rolling window is a short memory. Instead of remembering every reading forever, the device remembers the last few good readings and asks, "Does this new one look wildly different from what I just saw?"

> Key mental model: an anomaly rule compares a reading with recent context, not with panic.

## 🌍 Why This Matters

Many IoT problems are not impossible values. They are sudden jumps, flat-lined sensors, noisy probes, loose wires, or environmental changes. A value of `35 C` may be valid in one room and suspicious in another. Local baselines help the edge device notice changes without storing unlimited history.

| Idea | Meaning | Risk if ignored |
|---|---|---|
| Rolling window | Small recent sample history | Memory grows without bound |
| Baseline | Recent average behavior | Alerts lack context |
| Warm-up period | Minimum history before judgment | Startup false alarms |
| Threshold | Allowed difference from baseline | Either noisy alerts or missed changes |

## 📚 Concept Walkthrough

This lesson uses a simple absolute-difference rule. If a new value is far from the recent average after enough history exists, the reading is marked as anomalous.

This is not machine learning. It is a clear, explainable rule that a beginner can test and defend.

## 💻 Code Example

```python
from collections import deque
from dataclasses import dataclass, field
from statistics import fmean


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class AnomalyDecision:
    anomalous: bool
    reason: str
    baseline: float | None


@dataclass
class RollingBaseline:
    sensor_kind: str
    unit: str
    max_values: int = 5
    min_history: int = 3
    max_delta: float = 4.0
    values: deque[float] = field(init=False)

    def __post_init__(self) -> None:
        if self.max_values <= 0:
            raise ValueError("max_values must be positive")
        if self.min_history <= 0 or self.min_history > self.max_values:
            raise ValueError("min_history must fit inside max_values")
        if self.max_delta <= 0:
            raise ValueError("max_delta must be positive")
        self.values = deque(maxlen=self.max_values)

    def check(self, reading: SensorReading) -> AnomalyDecision:
        if reading.sensor_kind != self.sensor_kind or reading.unit != self.unit:
            raise ValueError("reading does not match this baseline")

        if len(self.values) < self.min_history:
            self.values.append(reading.value)
            return AnomalyDecision(False, "warming up baseline", None)

        baseline = fmean(self.values)
        difference = abs(reading.value - baseline)
        anomalous = difference > self.max_delta
        reason = "outside rolling baseline" if anomalous else "close to rolling baseline"

        if not anomalous:
            self.values.append(reading.value)

        return AnomalyDecision(anomalous, reason, baseline)


def demo() -> None:
    baseline = RollingBaseline("temperature", "celsius", max_delta=3.0)
    readings = [
        SensorReading("temperature", 21.0, "celsius", 1.0),
        SensorReading("temperature", 21.5, "celsius", 2.0),
        SensorReading("temperature", 22.0, "celsius", 3.0),
        SensorReading("temperature", 22.2, "celsius", 4.0),
        SensorReading("temperature", 35.0, "celsius", 5.0),
    ]

    for reading in readings:
        decision = baseline.check(reading)
        print(f"{reading.value}: anomalous={decision.anomalous}, reason={decision.reason}, baseline={decision.baseline}")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Alerting during startup before enough history exists.
- Adding anomalous readings into the baseline immediately.
- Keeping unlimited values on a small device.
- Using a threshold that no operator can explain.

## 💡 Reminder

A simple anomaly rule should be explainable before it is trusted.

## 🧼 Clean-Code Lens

- Keep the rolling baseline small and bounded.
- Use clear configuration names such as `min_history` and `max_delta`.
- Return a decision object instead of printing inside the rule.
- Make anomalous-reading behavior explicit.

## 🧪 Practice Tasks

1. Change `max_delta` and observe how the decision changes.
2. Add a humidity baseline with a different threshold.
3. Decide whether anomalous values should ever be added after human review.
4. Write one sentence that explains the warm-up period to a non-programmer.

## ✅ Knowledge Check

1. Why does the baseline need a warm-up period?
2. What keeps the rolling window bounded?
3. Why does the example avoid adding anomalous values to the baseline?
4. What does `max_delta` control?
5. Why is this rule not the same as machine learning?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: minimum history, deque maxlen, baseline poisoning, allowed difference, explainable rule
  WATCH: treating early samples as confident anomalies
END

PRACTICE
BEGIN
  CONSIDER: threshold tuning, separate baselines, review policy, plain-language warm-up
  WATCH: unlimited history or hidden alert logic
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.deque](https://docs.python.org/3.14/library/collections.html#collections.deque)
- [Official Python 3.14 documentation: statistics.fmean](https://docs.python.org/3.14/library/statistics.html#statistics.fmean)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Rolling windows give constrained devices a small local memory.
- Warm-up periods reduce startup false positives.
- Explainable anomaly rules are easier to test and operate.

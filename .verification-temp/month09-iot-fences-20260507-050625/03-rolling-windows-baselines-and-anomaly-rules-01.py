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

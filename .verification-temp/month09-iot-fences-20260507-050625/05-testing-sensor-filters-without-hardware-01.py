import unittest
from collections import deque
from dataclasses import dataclass, field
from statistics import fmean
from typing import Any


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class FilterDecision:
    status: str
    reason: str


@dataclass
class TemperatureFilter:
    values: deque[float] = field(default_factory=lambda: deque(maxlen=4))

    def normalize(self, message: dict[str, Any]) -> SensorReading:
        required = {"sensor_kind", "value", "unit", "sampled_at"}
        missing = required.difference(message)
        if missing:
            raise ValueError(f"missing keys: {sorted(missing)}")
        if str(message["sensor_kind"]).lower() != "temperature":
            raise ValueError("only temperature messages are supported in this lesson")
        unit = str(message["unit"]).lower()
        value = float(message["value"])
        if unit == "fahrenheit":
            value = (value - 32.0) * 5.0 / 9.0
            unit = "celsius"
        if unit != "celsius":
            raise ValueError("temperature unit must be celsius or fahrenheit")
        return SensorReading("temperature", value, unit, float(message["sampled_at"]))

    def classify(self, reading: SensorReading) -> FilterDecision:
        if not -40.0 <= reading.value <= 85.0:
            return FilterDecision("rejected", "outside physical teaching range")
        if len(self.values) >= 3 and abs(reading.value - fmean(self.values)) > 5.0:
            return FilterDecision("anomalous", "outside local baseline")
        self.values.append(reading.value)
        return FilterDecision("accepted", "fits current filter")


class TemperatureFilterTests(unittest.TestCase):
    def test_accepts_normal_message(self) -> None:
        filter_ = TemperatureFilter()
        reading = filter_.normalize({"sensor_kind": "temperature", "value": 22.0, "unit": "celsius", "sampled_at": 1})
        decision = filter_.classify(reading)
        self.assertEqual(decision.status, "accepted")

    def test_converts_fahrenheit(self) -> None:
        filter_ = TemperatureFilter()
        reading = filter_.normalize({"sensor_kind": "temperature", "value": 68.0, "unit": "fahrenheit", "sampled_at": 1})
        self.assertAlmostEqual(reading.value, 20.0)

    def test_rejects_missing_keys(self) -> None:
        filter_ = TemperatureFilter()
        with self.assertRaises(ValueError):
            filter_.normalize({"sensor_kind": "temperature", "value": 22.0})

    def test_rejects_impossible_temperature(self) -> None:
        filter_ = TemperatureFilter()
        decision = filter_.classify(SensorReading("temperature", 200.0, "celsius", 1))
        self.assertEqual(decision.status, "rejected")

    def test_detects_jump_after_warmup(self) -> None:
        filter_ = TemperatureFilter()
        for value in [20.0, 20.5, 21.0]:
            filter_.classify(SensorReading("temperature", value, "celsius", value))
        decision = filter_.classify(SensorReading("temperature", 34.0, "celsius", 4))
        self.assertEqual(decision.status, "anomalous")


if __name__ == "__main__":
    unittest.main()

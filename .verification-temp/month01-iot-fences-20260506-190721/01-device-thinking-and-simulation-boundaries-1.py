from dataclasses import dataclass
from time import time


@dataclass(frozen=True)
class SensorReading:
    sensor_id: str
    kind: str
    value: float
    unit: str
    timestamp: float


class SimulatedTemperatureSensor:
    def __init__(self, sensor_id: str, values: list[float]) -> None:
        self.sensor_id = sensor_id
        self._values = values
        self._index = 0

    def read(self) -> SensorReading:
        value = self._values[self._index % len(self._values)]
        self._index += 1
        return SensorReading(
            sensor_id=self.sensor_id,
            kind="temperature",
            value=value,
            unit="C",
            timestamp=time(),
        )


def classify_temperature(reading: SensorReading) -> str:
    if reading.kind != "temperature" or reading.unit != "C":
        return "unsupported"
    if reading.value < -40 or reading.value > 85:
        return "invalid"
    if reading.value >= 30:
        return "hot"
    if reading.value <= 5:
        return "cold"
    return "normal"


def main() -> None:
    sensor = SimulatedTemperatureSensor("sim-temp-01", [22.5, 23.0, 31.2])
    for _ in range(3):
        reading = sensor.read()
        print(reading, "=>", classify_temperature(reading))


if __name__ == "__main__":
    main()

from collections import deque
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Reading:
    sensor_kind: str
    value: float
    unit: str


@dataclass
class BoundedReadingWindow:
    max_readings: int
    readings: deque[Reading] = field(init=False)

    def __post_init__(self) -> None:
        if self.max_readings <= 0:
            raise ValueError("max_readings must be positive")
        self.readings = deque(maxlen=self.max_readings)

    def add(self, reading: Reading) -> None:
        validate_reading(reading)
        self.readings.append(reading)

    def average(self, sensor_kind: str) -> float | None:
        values = [reading.value for reading in self.readings if reading.sensor_kind == sensor_kind]
        if not values:
            return None
        return sum(values) / len(values)

    def summary(self) -> dict[str, float | int | None]:
        return {
            "stored_readings": len(self.readings),
            "temperature_average_celsius": self.average("temperature"),
            "battery_average_volt": self.average("battery"),
        }


def validate_reading(reading: Reading) -> None:
    if reading.sensor_kind == "temperature" and reading.unit == "celsius" and -40.0 <= reading.value <= 85.0:
        return
    if reading.sensor_kind == "battery" and reading.unit == "volt" and 0.0 <= reading.value <= 5.5:
        return
    raise ValueError("unsupported or out-of-range reading")


window = BoundedReadingWindow(max_readings=3)
for reading in [
    Reading("temperature", 21.0, "celsius"),
    Reading("battery", 3.9, "volt"),
    Reading("temperature", 22.0, "celsius"),
    Reading("temperature", 23.0, "celsius"),
]:
    window.add(reading)

print(window.summary())

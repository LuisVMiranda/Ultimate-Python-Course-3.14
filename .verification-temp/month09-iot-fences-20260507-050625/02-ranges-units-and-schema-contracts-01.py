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

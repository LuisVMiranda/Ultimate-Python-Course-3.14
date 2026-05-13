from dataclasses import dataclass
from enum import StrEnum


class ReadingStatus(StrEnum):
    ACCEPTED = "accepted"
    SUSPICIOUS = "suspicious"
    REJECTED = "rejected"


@dataclass(frozen=True)
class SensorReading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: float


@dataclass(frozen=True)
class ValidationResult:
    status: ReadingStatus
    reason: str


RANGES: dict[tuple[str, str], tuple[float, float]] = {
    ("temperature", "celsius"): (-40.0, 85.0),
    ("humidity", "percent"): (0.0, 100.0),
    ("battery", "volt"): (0.0, 5.5),
}


def validate_basic_contract(reading: SensorReading) -> ValidationResult:
    if not reading.sensor_kind or not reading.unit:
        return ValidationResult(ReadingStatus.REJECTED, "sensor kind and unit are required")
    if reading.sampled_at < 0:
        return ValidationResult(ReadingStatus.REJECTED, "sample time cannot be negative")

    allowed_range = RANGES.get((reading.sensor_kind, reading.unit))
    if allowed_range is None:
        return ValidationResult(ReadingStatus.REJECTED, "unsupported sensor kind or unit")

    low, high = allowed_range
    if not low <= reading.value <= high:
        return ValidationResult(ReadingStatus.REJECTED, "value outside the possible range")

    if reading.sensor_kind == "temperature" and reading.value >= 70.0:
        return ValidationResult(ReadingStatus.SUSPICIOUS, "temperature is possible but high")

    return ValidationResult(ReadingStatus.ACCEPTED, "reading fits the basic contract")


def demo() -> None:
    readings = [
        SensorReading("temperature", 22.4, "celsius", 10.0),
        SensorReading("temperature", 900.0, "celsius", 11.0),
        SensorReading("humidity", 96.0, "percent", 12.0),
        SensorReading("temperature", 72.0, "celsius", 13.0),
    ]
    for reading in readings:
        result = validate_basic_contract(reading)
        print(f"{reading.sensor_kind}={reading.value} {reading.unit}: {result.status} ({result.reason})")


if __name__ == "__main__":
    demo()

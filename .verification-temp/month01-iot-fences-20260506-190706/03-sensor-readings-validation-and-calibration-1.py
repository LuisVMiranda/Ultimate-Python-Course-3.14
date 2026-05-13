from dataclasses import dataclass


@dataclass(frozen=True)
class RawReading:
    sensor_id: str
    value: float
    unit: str


@dataclass(frozen=True)
class ValidatedReading:
    sensor_id: str
    raw_value: float
    corrected_value: float
    unit: str
    status: str


def validate_temperature(reading: RawReading, offset: float = 0.0) -> ValidatedReading:
    if reading.unit != "C":
        return ValidatedReading(reading.sensor_id, reading.value, reading.value, reading.unit, "unsupported-unit")

    corrected = reading.value + offset
    if reading.value < -40 or reading.value > 85:
        status = "raw-out-of-range"
    elif corrected < -40 or corrected > 85:
        status = "corrected-out-of-range"
    else:
        status = "ok"

    return ValidatedReading(
        sensor_id=reading.sensor_id,
        raw_value=reading.value,
        corrected_value=round(corrected, 2),
        unit=reading.unit,
        status=status,
    )


def should_alert(reading: ValidatedReading, hot_limit: float = 30.0) -> bool:
    return reading.status == "ok" and reading.corrected_value >= hot_limit


def main() -> None:
    samples = [
        RawReading("sim-temp-01", 23.2, "C"),
        RawReading("sim-temp-01", 92.0, "C"),
        RawReading("sim-temp-02", 75.0, "F"),
    ]
    for sample in samples:
        checked = validate_temperature(sample, offset=-1.2)
        print(checked, "alert:", should_alert(checked))


if __name__ == "__main__":
    main()

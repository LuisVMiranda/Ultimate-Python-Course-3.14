import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SensorReading:
    site_code: str
    zone_code: str
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str


def clean_topic_segment(value: str) -> str:
    segment = value.strip().lower().replace("_", "-")
    if not segment or any(character in segment for character in " #+"):
        raise ValueError(f"unsafe topic segment: {value!r}")
    if len(segment) > 32:
        raise ValueError("topic segment is too long for this course example")
    return segment


def build_topic(reading: SensorReading) -> str:
    parts = [
        clean_topic_segment(reading.site_code),
        clean_topic_segment(reading.zone_code),
        clean_topic_segment(reading.sensor_kind),
    ]
    return "/".join(parts)


def validate_reading(reading: SensorReading) -> None:
    if reading.sensor_kind not in {"temperature", "humidity", "battery"}:
        raise ValueError("unsupported sensor kind")
    if reading.unit not in {"celsius", "percent", "volt"}:
        raise ValueError("unsupported unit")
    if not -40.0 <= reading.value <= 100.0:
        raise ValueError("reading outside beginner example range")
    if "@" in reading.site_code or "serial" in reading.site_code.lower():
        raise ValueError("site_code appears to contain private identity data")


def build_payload(reading: SensorReading) -> str:
    validate_reading(reading)
    public_payload = {
        "sensor_kind": reading.sensor_kind,
        "value": reading.value,
        "unit": reading.unit,
        "sampled_at": reading.sampled_at,
        "schema_version": 1,
    }
    return json.dumps(public_payload, separators=(",", ":"), sort_keys=True)


def main() -> None:
    reading = SensorReading(
        site_code="site-a",
        zone_code="greenhouse-2",
        sensor_kind="temperature",
        value=23.4,
        unit="celsius",
        sampled_at="2026-05-07T12:00:00Z",
    )

    print(build_topic(reading))
    print(build_payload(reading))
    print(asdict(reading)["sensor_kind"])


if __name__ == "__main__":
    main()
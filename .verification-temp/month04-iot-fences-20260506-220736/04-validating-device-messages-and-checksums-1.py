from dataclasses import dataclass


@dataclass(frozen=True)
class Telemetry:
    temperature_c: float
    humidity_percent: float
    status: str


def checksum(payload: str) -> int:
    return sum(payload.encode("utf-8")) % 256


def parse_fields(payload: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for part in payload.split(","):
        key, separator, value = part.partition("=")
        if separator != "=":
            raise ValueError(f"bad field: {part!r}")
        fields[key.strip().upper()] = value.strip()
    return fields


def validate_message(line: str) -> Telemetry:
    payload, separator, checksum_text = line.rpartition(",SUM=")
    if separator != ",SUM=":
        raise ValueError("missing checksum")

    expected = int(checksum_text)
    actual = checksum(payload)
    if expected != actual:
        raise ValueError("checksum mismatch")

    fields = parse_fields(payload)
    required = {"TEMP", "HUM", "STATUS"}
    missing = required - fields.keys()
    if missing:
        raise ValueError(f"missing fields: {sorted(missing)}")

    temperature = float(fields["TEMP"])
    humidity = float(fields["HUM"])
    status = fields["STATUS"].upper()

    if not -40.0 <= temperature <= 85.0:
        raise ValueError("temperature outside expected range")
    if not 0.0 <= humidity <= 100.0:
        raise ValueError("humidity outside expected range")
    if status not in {"OK", "WARN", "ERROR"}:
        raise ValueError("unknown device status")

    return Telemetry(temperature_c=temperature, humidity_percent=humidity, status=status)


payload = "TEMP=22.4,HUM=44.0,STATUS=OK"
line = f"{payload},SUM={checksum(payload)}"
print(validate_message(line))
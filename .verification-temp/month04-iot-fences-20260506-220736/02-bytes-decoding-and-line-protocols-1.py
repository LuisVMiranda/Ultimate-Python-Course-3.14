from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedLine:
    fields: dict[str, str]
    error: str | None = None


def decode_line(raw_line: bytes) -> str:
    try:
        return raw_line.decode("utf-8", errors="strict").strip()
    except UnicodeDecodeError as exc:
        raise ValueError("line is not valid UTF-8") from exc


def parse_key_value_line(text: str) -> ParsedLine:
    if not text:
        return ParsedLine(fields={}, error="empty line")

    fields: dict[str, str] = {}
    for part in text.split(","):
        if "=" not in part:
            return ParsedLine(fields=fields, error=f"missing '=' in {part!r}")
        key, value = part.split("=", 1)
        key = key.strip().upper()
        value = value.strip()
        if not key or not value:
            return ParsedLine(fields=fields, error="empty key or value")
        fields[key] = value

    return ParsedLine(fields=fields)


raw_messages = [
    b"TEMP=22.4,HUM=44.0,STATUS=OK",
    b"TEMP=bad,HUM=44.0,STATUS=OK",
]

for raw_message in raw_messages:
    text = decode_line(raw_message)
    print(parse_key_value_line(text))
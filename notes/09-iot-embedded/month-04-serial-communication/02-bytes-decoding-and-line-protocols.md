# Bytes, Decoding, and Line Protocols

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between bytes and text.
- Decode device messages with explicit UTF-8 handling.
- Parse a simple `KEY=VALUE` line protocol.
- Keep malformed input visible instead of silently accepting it.

## 🧠 Layman Explanation

Bytes are the raw packages. Text is what you get after opening the packages using the right language rules. If you open the package with the wrong rules, the message can become corrupted or fail to open.

> Key mental model: decode first, parse second, validate third.

## 🌍 Why This Matters

Many small devices send human-readable telemetry because it is easy to debug with a serial monitor. That is useful, but text still needs rules. Professional code should say which encoding it expects, which fields are required, and what happens when a line is malformed.

| Layer | Responsibility | Failure example |
|---|---|---|
| Bytes | Raw device output | Invalid UTF-8 byte |
| Decoding | Bytes to text | Wrong encoding or broken line |
| Parsing | Text to fields | Missing `=` separator |
| Validation | Fields to trusted data | Temperature outside expected range |

## 📚 Concept Walkthrough

A simple telemetry line might look like this:

```text
TEMP=22.4,HUM=44.0,STATUS=OK
```

This is not JSON, CSV, or a Python dictionary. It is a small custom protocol. That means your code must be honest about the rules.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Calling `str(raw_bytes)` and accidentally keeping the `b'...'` wrapper.
- Using `errors="ignore"` and losing evidence that the device sent bad data.
- Letting duplicate fields silently overwrite earlier values without a decision.
- Treating parsed strings as trusted numbers before conversion and validation.

## 💡 Reminder

Bad input is information. Preserve it as an error state instead of making the program pretend everything is fine.

## 🧼 Clean-Code Lens

- Put decoding in one small function.
- Put protocol parsing in a separate function.
- Return structured errors that tests can check.
- Avoid logging raw device identifiers unless the user explicitly needs them.

## 🧪 Practice Tasks

1. Reject duplicate keys and include the duplicated key name in the error.
2. Require `TEMP`, `HUM`, and `STATUS` fields.
3. Add a `DEVICE` field but replace its value with `"redacted"` before reporting.

## ✅ Knowledge Check

1. Why should bytes be decoded with an explicit encoding?
2. Why is `errors="ignore"` risky for device telemetry?
3. What does the parser return when a comma-separated part has no `=`?
4. Which layer should convert `"22.4"` into a float: parsing or validation?
5. Why can a custom line protocol be useful for beginner device work?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: bytes, UTF-8, visible errors, parse layer, validation layer
  WATCH: silently losing malformed input
END

PRACTICE
BEGIN
  CONSIDER: seen keys set, required fields, redaction before report
  WATCH: overwriting duplicate values
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: bytes and bytearray](https://docs.python.org/3.14/library/stdtypes.html#binary-sequence-types-bytes-bytearray-memoryview)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [pySerial short introduction: readline](https://pyserial.readthedocs.io/en/latest/shortintro.html#readline)

## 🧭 Takeaways

- Device text starts as bytes.
- Decoding, parsing, and validation are different jobs.
- Strict decoding helps learners notice real communication problems.

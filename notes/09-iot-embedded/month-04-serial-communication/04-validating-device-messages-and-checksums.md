# Validating Device Messages and Checksums

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Validate required telemetry fields.
- Convert string fields into safe numeric values.
- Use a small checksum to detect accidental message corruption.
- Explain what checksums can and cannot prove.

## 🧠 Layman Explanation

A checksum is like a quick receipt total. If the numbers do not match, something probably changed in the message. It does not prove that the sender is trustworthy, but it helps catch simple corruption.

> Key mental model: validation decides whether a parsed message is safe enough for the next step.

## 🌍 Why This Matters

Serial links can pick up noise, split messages, or receive unexpected output after a device restarts. Professional readers validate the message before using it to trigger an alert, write a report, or control hardware.

| Check | Example | Why it matters |
|---|---|---|
| Required fields | `TEMP`, `HUM`, `STATUS`, `SUM` | Missing data is not trusted |
| Numeric conversion | `TEMP=22.4` | Strings are not measurements yet |
| Range check | humidity 0 to 100 | Impossible readings are stopped |
| Checksum | `SUM=123` | Detects accidental text changes |

## 📚 Concept Walkthrough

This lesson uses a simple teaching checksum: add the byte values of the payload and keep the result modulo 256. Real protocols may use stronger checks such as CRCs, but the habit is the same: define the rule, verify it before trusting the message, and report failures clearly.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating a checksum as security authentication.
- Calculating the checksum over a different payload than the sender used.
- Validating ranges after writing the data to a report.
- Allowing `float()` errors to crash the whole reader without a clear message.

## 💡 Reminder

A checksum catches many accidental changes. It does not prove identity, permission, or safety to control equipment.

## 🧼 Clean-Code Lens

- Keep checksum calculation deterministic and documented.
- Validate required fields before using optional fields.
- Use clear status values instead of magic strings scattered through code.
- Keep actuator decisions out of telemetry parsing lessons.

## 🧪 Practice Tasks

1. Add a `BATTERY` field with a valid range from 0 to 100.
2. Return a validation result object instead of raising immediately.
3. Add a test case for a checksum mismatch.

## ✅ Knowledge Check

1. What does the teaching checksum detect?
2. Why should a checksum not be described as authentication?
3. Why should humidity be range-checked?
4. What happens if `SUM` is missing?
5. Why should validation happen before report writing?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: corruption detection, not trust proof, numeric range, missing SUM
  WATCH: confusing checksum with security
END

PRACTICE
BEGIN
  CONSIDER: required set, result dataclass, assertRaises or error status
  WATCH: checksum payload must match exactly
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: struct](https://docs.python.org/3.14/library/struct.html)

## 🧭 Takeaways

- Parsed data is not trusted data.
- Range checks protect downstream decisions.
- Checksums are useful reliability tools, not security tools.

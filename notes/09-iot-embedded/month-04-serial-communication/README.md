# Month 04: Serial Communication

## 🎯 Month Goal

This month teaches learners how Python programs can read device-like data from serial-style streams without needing real hardware. By the end, learners can explain serial ports, byte streams, line framing, timeouts, buffering, validation, checksums, and simulated serial tests, then build a safe local device data reader capstone.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Serial stream mental models | Explain ports, baud rate, bytes, and message framing. |
| 2 | Text protocols and decoding | Decode bytes into trusted text messages without hiding bad data. |
| 3 | Timeouts, buffers, and validation | Read bounded samples, reject malformed messages, and avoid busy waits. |
| 4 | Tested reader capstone | Build a simulated serial reader that writes a privacy-safe report. |

## 📚 Lessons

1. `01-serial-ports-streams-and-framing.md`
2. `02-bytes-decoding-and-line-protocols.md`
3. `03-timeouts-buffering-and-safe-read-loops.md`
4. `04-validating-device-messages-and-checksums.md`
5. `05-testing-serial-readers-without-hardware.md`
6. `06-device-data-reader-capstone.md`

## 🧪 Capstone

Build a **device data reader** that can:

- Read simulated serial bytes one line at a time.
- Decode UTF-8 messages safely.
- Parse `KEY=VALUE` telemetry fields.
- Validate required fields, numeric ranges, and checksums.
- Separate reader, parser, validator, report writer, and tests.
- Write a local JSON report without absolute paths, real port names, usernames, or device identifiers.
- Run deterministic `unittest` checks without hardware.

## 🧼 Quality Gates

- Learner can explain serial communication as a timed byte stream, not as magic device access.
- Learner can describe why message boundaries must be explicit.
- Learner can decode bytes without silently trusting invalid data.
- Learner can avoid infinite read loops and busy waits.
- Learner can test serial parsing with fake streams before touching hardware.
- Learner can explain what must be reviewed before connecting to a real port.

## 🔗 Core References

- [Official Python 3.14 documentation: io](https://docs.python.org/3.14/library/io.html)
- [Official Python 3.14 documentation: bytes and bytearray](https://docs.python.org/3.14/library/stdtypes.html#binary-sequence-types-bytes-bytearray-memoryview)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [pySerial official documentation](https://pyserial.readthedocs.io/)

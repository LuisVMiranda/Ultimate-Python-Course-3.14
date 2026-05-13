# Testing Serial Readers Without Hardware

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a fake serial stream for repeatable tests.
- Test decoding, framing, parsing, and validation separately.
- Use `unittest` to check good and bad device messages.
- Explain what simulation proves and what it does not prove.

## 🧠 Layman Explanation

Testing without hardware is like practicing with a driving simulator. It cannot prove the road is safe, but it can prove that you know how to steer, brake, and respond to predictable situations.

> Key mental model: fake the hardware boundary, not the rules you are trying to test.

## 🌍 Why This Matters

Hardware can be unavailable, expensive, flaky, or unsafe to exercise repeatedly. A professional Python project should still test the software rules every time: message framing, decoding, validation, timeout accounting, and report safety.

| Test target | Fake input | Expected proof |
|---|---|---|
| Framing | Split byte chunks | Complete lines are reconstructed |
| Decoding | Invalid byte sequence | Bad text is rejected |
| Validation | Out-of-range humidity | Message is not trusted |
| Timeout handling | Empty reads | Timeout count is reported |

## 📚 Concept Walkthrough

Instead of importing a serial library in every function, depend on a tiny reader shape: an object with a `read(size)` method. A real adapter can satisfy that shape later. A fake stream can satisfy it now.

## 💻 Code Example

```python
import unittest
from dataclasses import dataclass


@dataclass
class FakeSerial:
    chunks: list[bytes]

    def read(self, size: int) -> bytes:
        if not self.chunks:
            return b""
        chunk = self.chunks.pop(0)
        head = chunk[:size]
        tail = chunk[size:]
        if tail:
            self.chunks.insert(0, tail)
        return head


def collect_one_line(reader: FakeSerial, max_reads: int = 5) -> bytes:
    buffer = b""
    for _ in range(max_reads):
        chunk = reader.read(16)
        if not chunk:
            continue
        buffer += chunk
        if b"\n" in buffer:
            line, _remaining = buffer.split(b"\n", 1)
            return line.strip()
    raise TimeoutError("no complete serial line received")


class SerialReaderTests(unittest.TestCase):
    def test_collects_split_line(self) -> None:
        reader = FakeSerial([b"TEMP=22.", b"4\n"])
        self.assertEqual(collect_one_line(reader), b"TEMP=22.4")

    def test_times_out_without_newline(self) -> None:
        reader = FakeSerial([b"TEMP=22.4", b"", b""])
        with self.assertRaises(TimeoutError):
            collect_one_line(reader, max_reads=3)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only the happy path.
- Making fake streams too different from real serial behavior.
- Importing hardware libraries inside parsing functions.
- Claiming that simulation proves wiring, voltage, permissions, or port settings.

## 💡 Reminder

Simulation proves your software contract. Physical hardware still needs separate connection, safety, and integration checks.

## 🧼 Clean-Code Lens

- Keep hardware adapters thin.
- Keep parsing functions pure when possible.
- Use fake streams to test edge cases quickly.
- Put real port access behind explicit configuration and user consent.

## 🧪 Practice Tasks

1. Add a test for invalid UTF-8 bytes.
2. Add a fake stream that returns one byte at a time.
3. Add a test proving that an empty stream raises `TimeoutError`.

## ✅ Knowledge Check

1. What does a fake serial stream let you test?
2. Why should parsing functions avoid importing hardware libraries?
3. What does simulation not prove?
4. Why is a timeout test important?
5. What reader method shape does this lesson use?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: read method, deterministic chunks, software rules, hardware limits
  WATCH: overclaiming simulation results
END

PRACTICE
BEGIN
  CONSIDER: UnicodeDecodeError, one-byte chunks, assertRaises TimeoutError
  WATCH: tests that depend on real time or real ports
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pySerial official documentation: testing ports](https://pyserial.readthedocs.io/en/latest/shortintro.html#testing-ports)

## 🧭 Takeaways

- Fake streams make serial logic testable without hardware.
- Good tests include missing terminators, empty reads, and malformed bytes.
- Real hardware integration remains a separate safety step.

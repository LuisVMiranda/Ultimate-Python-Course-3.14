# Serial Ports, Streams, and Framing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain serial communication in everyday language.
- Describe why Python receives bytes, not ready-made sensor objects.
- Use explicit line framing to split a stream into messages.
- Identify why real serial ports need timeouts and safe boundaries.

## 🧠 Layman Explanation

A serial connection is like a narrow checkout lane where items arrive one after another. The Python program does not receive a whole spreadsheet or a complete object. It receives a stream of bytes and must decide where each message starts and ends.

> Key mental model: serial communication is a byte stream, so your program must create trustworthy message boundaries.

## 🌍 Why This Matters

Serial links appear in Arduino boards, GPS receivers, lab instruments, barcode scanners, USB adapters, and industrial controllers. Professional Python code should not assume that every read returns one perfect message. Devices can pause, reset, split a line, send noise, or produce partial data.

| Term | Plain meaning | Practical use |
|---|---|---|
| Port | Named connection to a device | `COM3`, `/dev/ttyUSB0`, or a simulated reader |
| Baud rate | Communication speed setting | Must match the device configuration |
| Byte stream | Ordered bytes over time | Must be decoded and framed |
| Frame | One complete message | Often ends with `\n`, `\r\n`, or a custom marker |

## 📚 Concept Walkthrough

Line-based protocols are common in beginner device projects because they are easy to inspect. A device might send this:

```text
TEMP=22.4,HUM=44.0,STATUS=OK
TEMP=22.6,HUM=43.8,STATUS=OK
```

The newline is the frame boundary. Without it, Python cannot know whether `TEMP=22.4` is complete or just the first part of a longer message.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class SerialFrame:
    number: int
    payload: str


def split_frames(chunks: list[bytes]) -> list[SerialFrame]:
    buffer = b""
    frames: list[SerialFrame] = []

    for chunk in chunks:
        if not chunk:
            continue
        buffer += chunk
        while b"\n" in buffer:
            raw_line, buffer = buffer.split(b"\n", 1)
            text = raw_line.decode("utf-8", errors="strict").strip()
            if text:
                frames.append(SerialFrame(number=len(frames) + 1, payload=text))

    return frames


demo_chunks = [
    b"TEMP=22.",
    b"4,HUM=44.0,STATUS=OK\nTEMP=22.6",
    b",HUM=43.8,STATUS=OK\n",
]

for frame in split_frames(demo_chunks):
    print(frame)
```

## ⚠️ Common Mistakes

- Assuming one `read()` call equals one device message.
- Forgetting that a newline can be split across multiple chunks.
- Decoding bytes before the frame is complete.
- Letting a buffer grow forever when a device stops sending terminators.

## 💡 Reminder

Choose a framing rule before parsing values. A parser cannot be reliable if it does not know what one message is.

## 🧼 Clean-Code Lens

- Keep byte collection separate from message parsing.
- Name protocol pieces clearly: `chunk`, `buffer`, `raw_line`, `payload`.
- Reject impossible or oversized frames before trusting them.
- Treat real port names and device identifiers as sensitive operational details.

## 🧪 Practice Tasks

1. Change the example so it accepts `\r\n` line endings.
2. Add a `max_frame_bytes` limit and reject oversized buffered messages.
3. Add a counter for empty frames so the program can report noisy output.

## ✅ Knowledge Check

1. Why is serial communication described as a stream?
2. What problem does a newline solve in a line-based protocol?
3. Why can one read operation contain half a message or multiple messages?
4. What should a program do if the buffer grows without finding a frame ending?
5. Why should port names not be written into public portfolio reports?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: ordered bytes, explicit boundary, partial chunks, timeout, privacy
  WATCH: assuming read equals message
END

PRACTICE
BEGIN
  CONSIDER: normalize line endings, max length, reject before parse
  WATCH: unbounded buffer growth
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: io](https://docs.python.org/3.14/library/io.html)
- [Official Python 3.14 documentation: binary sequence types](https://docs.python.org/3.14/library/stdtypes.html#binary-sequence-types-bytes-bytearray-memoryview)
- [pySerial official documentation](https://pyserial.readthedocs.io/)

## 🧭 Takeaways

- Serial data arrives over time as bytes.
- Message framing is a design decision, not a detail to guess later.
- Simulated chunks are enough to practice the core software contract.

# Timeouts, Buffering, and Safe Read Loops

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why serial readers need timeouts.
- Build a bounded read loop that avoids busy waiting.
- Track complete lines, empty reads, and oversized buffers.
- Describe how performance and reliability concerns meet in device loops.

## 🧠 Layman Explanation

A serial reader is like waiting for someone to answer a question. You should wait long enough to be fair, but not forever. If no answer comes, your program should record a timeout and decide what to do next.

> Key mental model: a safe loop has a stopping condition, a waiting strategy, and a maximum amount of memory it will hold.

## 🌍 Why This Matters

Device software often runs for long periods. A small mistake like an infinite loop, no sleep, or unbounded buffer can drain a battery, freeze a terminal, fill memory, or hide that a device disconnected.

| Risk | Cause | Safer habit |
|---|---|---|
| Busy wait | Loop repeats with no pause | Sleep briefly after empty reads |
| Hang | No sample limit or deadline | Use max attempts or timeout |
| Memory growth | No frame terminator arrives | Enforce max buffer size |
| Hidden disconnect | Empty reads ignored forever | Count timeouts and report them |

## 📚 Concept Walkthrough

Real serial libraries usually let you set a read timeout. In simulation, you can model that behavior by returning `b""` when no bytes are available. Your reader should treat that as a timeout-like event, not as a valid message.

## 💻 Code Example

```python
from dataclasses import dataclass
from time import sleep


@dataclass
class FakeSerialStream:
    chunks: list[bytes]

    def read(self, size: int) -> bytes:
        if size < 1:
            raise ValueError("size must be positive")
        if not self.chunks:
            return b""
        chunk = self.chunks.pop(0)
        head = chunk[:size]
        tail = chunk[size:]
        if tail:
            self.chunks.insert(0, tail)
        return head


def read_lines(
    stream: FakeSerialStream,
    *,
    max_reads: int,
    max_buffer_bytes: int,
    idle_sleep_seconds: float = 0.001,
) -> list[bytes]:
    if max_reads < 1:
        raise ValueError("max_reads must be positive")
    if max_buffer_bytes < 1:
        raise ValueError("max_buffer_bytes must be positive")

    buffer = b""
    lines: list[bytes] = []

    for _ in range(max_reads):
        chunk = stream.read(16)
        if not chunk:
            sleep(idle_sleep_seconds)
            continue

        buffer += chunk
        if len(buffer) > max_buffer_bytes:
            raise ValueError("serial buffer exceeded safe limit")

        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if line.strip():
                lines.append(line.strip())

    return lines


stream = FakeSerialStream([b"TEMP=22.", b"4\n", b"", b"HUM=44.0\n"])
print(read_lines(stream, max_reads=6, max_buffer_bytes=80))
```

## ⚠️ Common Mistakes

- Using `while True` before defining a clean exit path.
- Sleeping for too long and making the program feel frozen.
- Sleeping for too little and wasting CPU.
- Keeping leftover bytes forever after malformed output.

## 💡 Reminder

Timeouts are not failures by themselves. They are signals that the reader should stay bounded and report what happened.

## 🧼 Clean-Code Lens

- Put loop limits in named parameters.
- Validate limit values before the loop starts.
- Keep sleep durations short and explicit.
- Store timeout counts in reports without exposing real port details.

## 🧪 Practice Tasks

1. Return both `lines` and `timeout_count` from the reader.
2. Add `max_lines` so the program can stop after enough complete messages.
3. Add a test that proves an oversized buffer raises `ValueError`.

## ✅ Knowledge Check

1. Why is `while True` risky in device-reader examples?
2. What does `b""` represent in this simulated stream?
3. Why should a reader enforce `max_buffer_bytes`?
4. How does a short sleep help performance and battery life?
5. Why should timeout counts appear in a local report?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: exit conditions, empty read, memory limit, CPU use, observability
  WATCH: treating timeout as valid telemetry
END

PRACTICE
BEGIN
  CONSIDER: return dataclass, max_lines break, unittest assertRaises
  WATCH: sleeping inside tests longer than necessary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: io](https://docs.python.org/3.14/library/io.html)
- [pySerial API documentation: Serial timeout behavior](https://pyserial.readthedocs.io/en/latest/pyserial_api.html)

## 🧭 Takeaways

- Serial read loops need bounded waiting and bounded memory.
- Empty reads should be counted and explained.
- Safe simulated loops prepare learners for real hardware without requiring it.

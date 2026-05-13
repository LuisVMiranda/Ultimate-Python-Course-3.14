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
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
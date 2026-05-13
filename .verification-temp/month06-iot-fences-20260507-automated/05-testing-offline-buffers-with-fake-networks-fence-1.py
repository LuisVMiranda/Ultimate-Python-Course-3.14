import json
import unittest
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class PendingReading:
    idempotency_key: str
    value: float
    unit: str


@dataclass
class FakeNetwork:
    available: bool
    accepted_keys: set[str] = field(default_factory=set)

    def send(self, reading: PendingReading) -> bool:
        if not self.available:
            return False
        self.accepted_keys.add(reading.idempotency_key)
        return True


class TinyBuffer:
    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, reading: PendingReading) -> None:
        if reading.unit != "celsius" or not -40.0 <= reading.value <= 85.0:
            raise ValueError("invalid temperature reading")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(asdict(reading), sort_keys=True) + "\n")

    def load(self) -> list[PendingReading]:
        if not self.path.exists():
            return []
        readings: list[PendingReading] = []
        with self.path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    readings.append(PendingReading(**json.loads(line)))
        return readings

    def replace(self, readings: list[PendingReading]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as file:
            for reading in readings:
                file.write(json.dumps(asdict(reading), sort_keys=True) + "\n")


def collect_or_buffer(reading: PendingReading, network: FakeNetwork, buffer: TinyBuffer) -> str:
    if network.send(reading):
        return "sent"
    buffer.append(reading)
    return "buffered"


def replay_buffer(buffer: TinyBuffer, network: FakeNetwork) -> int:
    remaining: list[PendingReading] = []
    sent = 0
    for reading in buffer.load():
        if reading.idempotency_key in network.accepted_keys:
            sent += 1
            continue
        if network.send(reading):
            sent += 1
        else:
            remaining.append(reading)
    buffer.replace(remaining)
    return sent


class OfflineBufferTests(unittest.TestCase):
    def setUp(self) -> None:
        self.path = Path(".verification-temp/iot-month06-tests/pending.jsonl")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8")

    def test_buffers_when_network_is_down(self) -> None:
        buffer = TinyBuffer(self.path)
        network = FakeNetwork(available=False)
        state = collect_or_buffer(PendingReading("demo-001", 21.0, "celsius"), network, buffer)
        self.assertEqual(state, "buffered")
        self.assertEqual(len(buffer.load()), 1)

    def test_rejects_invalid_before_storage(self) -> None:
        buffer = TinyBuffer(self.path)
        with self.assertRaises(ValueError):
            buffer.append(PendingReading("demo-002", 200.0, "celsius"))
        self.assertEqual(buffer.load(), [])

    def test_replays_after_recovery(self) -> None:
        buffer = TinyBuffer(self.path)
        buffer.append(PendingReading("demo-003", 22.5, "celsius"))
        sent = replay_buffer(buffer, FakeNetwork(available=True))
        self.assertEqual(sent, 1)
        self.assertEqual(buffer.load(), [])

    def test_duplicate_key_does_not_remain_pending(self) -> None:
        buffer = TinyBuffer(self.path)
        buffer.append(PendingReading("demo-004", 23.0, "celsius"))
        network = FakeNetwork(available=True, accepted_keys={"demo-004"})
        sent = replay_buffer(buffer, network)
        self.assertEqual(sent, 1)
        self.assertEqual(buffer.load(), [])


if __name__ == "__main__":
    unittest.main()

from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    sensor_kind: str
    value: float
    unit: str
    sampled_at: str


@dataclass
class FakeNetwork:
    available: bool
    sent_payloads: list[str]

    def send(self, payload: str) -> bool:
        if not self.available:
            return False
        self.sent_payloads.append(payload)
        return True


@dataclass
class LoggingDecision:
    state: str
    reason: str
    buffered_count: int
    sent_count: int


def validate_reading(reading: Reading) -> None:
    if reading.sensor_kind != "temperature":
        raise ValueError("only temperature is supported in this first model")
    if reading.unit != "celsius":
        raise ValueError("temperature readings must use celsius")
    if not -40.0 <= reading.value <= 85.0:
        raise ValueError("temperature outside expected device range")
    if not reading.sampled_at.endswith("Z"):
        raise ValueError("timestamp should use a simple UTC-style demo format")


def encode_payload(reading: Reading) -> str:
    validate_reading(reading)
    return f"{reading.sampled_at}|{reading.sensor_kind}|{reading.value:.1f}|{reading.unit}"


def log_reading(reading: Reading, network: FakeNetwork, buffer: list[str], max_buffer_size: int) -> LoggingDecision:
    try:
        payload = encode_payload(reading)
    except ValueError as exc:
        return LoggingDecision("dropped", str(exc), len(buffer), len(network.sent_payloads))

    if network.send(payload):
        return LoggingDecision("sent", "network accepted reading", len(buffer), len(network.sent_payloads))

    if len(buffer) >= max_buffer_size:
        return LoggingDecision("dropped", "offline buffer is full", len(buffer), len(network.sent_payloads))

    buffer.append(payload)
    return LoggingDecision("buffered", "network unavailable; saved for replay", len(buffer), len(network.sent_payloads))


def demo() -> None:
    readings = [
        Reading("temperature", 22.4, "celsius", "2026-05-07T12:00:00Z"),
        Reading("temperature", 23.1, "celsius", "2026-05-07T12:00:05Z"),
        Reading("temperature", 140.0, "celsius", "2026-05-07T12:00:10Z"),
    ]
    network = FakeNetwork(available=False, sent_payloads=[])
    buffer: list[str] = []

    for reading in readings:
        decision = log_reading(reading, network, buffer, max_buffer_size=2)
        print(f"{decision.state}: {decision.reason}")

    network.available = True
    while buffer:
        payload = buffer.pop(0)
        network.send(payload)

    print(f"sent={len(network.sent_payloads)} buffered={len(buffer)}")


if __name__ == "__main__":
    demo()

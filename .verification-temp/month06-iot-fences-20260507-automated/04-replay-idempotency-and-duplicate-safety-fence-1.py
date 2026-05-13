import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class ReplayRecord:
    idempotency_key: str
    payload: str


@dataclass(frozen=True)
class ReceiverResult:
    accepted: bool
    duplicate: bool
    reason: str


@dataclass
class FakeReceiver:
    accepted_keys: set[str] = field(default_factory=set)
    stored_payloads: list[str] = field(default_factory=list)

    def receive(self, record: ReplayRecord) -> ReceiverResult:
        if not record.idempotency_key.startswith("demo-"):
            return ReceiverResult(False, False, "unsafe or missing idempotency key")
        try:
            json.loads(record.payload)
        except json.JSONDecodeError:
            return ReceiverResult(False, False, "payload is not valid JSON")

        if record.idempotency_key in self.accepted_keys:
            return ReceiverResult(True, True, "duplicate ignored safely")

        self.accepted_keys.add(record.idempotency_key)
        self.stored_payloads.append(record.payload)
        return ReceiverResult(True, False, "accepted new record")


def replay(records: list[ReplayRecord], receiver: FakeReceiver) -> dict[str, int]:
    summary = {"accepted": 0, "duplicates": 0, "rejected": 0}
    for record in records:
        result = receiver.receive(record)
        if result.duplicate:
            summary["duplicates"] += 1
        elif result.accepted:
            summary["accepted"] += 1
        else:
            summary["rejected"] += 1
    return summary


def demo() -> None:
    payload = json.dumps({"sensor_kind": "temperature", "value": 22.9, "unit": "celsius"})
    records = [
        ReplayRecord("demo-reading-001", payload),
        ReplayRecord("demo-reading-001", payload),
        ReplayRecord("real-serial-123", payload),
    ]
    receiver = FakeReceiver()
    print(replay(records, receiver))
    print(f"stored payloads={len(receiver.stored_payloads)}")


if __name__ == "__main__":
    demo()

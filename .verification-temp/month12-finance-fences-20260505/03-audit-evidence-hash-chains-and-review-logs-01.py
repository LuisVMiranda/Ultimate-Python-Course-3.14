from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass


GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class AuditEvent:
    sequence: int
    timestamp: str
    action: str
    safe_payload: dict[str, object]
    previous_hash: str
    event_hash: str


def canonical_json(data: dict[str, object]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def hash_event_body(body: dict[str, object]) -> str:
    return hashlib.sha256(canonical_json(body).encode("utf-8")).hexdigest()


def create_event(
    sequence: int,
    timestamp: str,
    action: str,
    safe_payload: dict[str, object],
    previous_hash: str,
) -> AuditEvent:
    body = {
        "sequence": sequence,
        "timestamp": timestamp,
        "action": action,
        "safe_payload": safe_payload,
        "previous_hash": previous_hash,
    }
    return AuditEvent(
        sequence=sequence,
        timestamp=timestamp,
        action=action,
        safe_payload=safe_payload,
        previous_hash=previous_hash,
        event_hash=hash_event_body(body),
    )


def validate_chain(events: list[AuditEvent]) -> list[str]:
    warnings: list[str] = []
    expected_previous = GENESIS_HASH

    for expected_sequence, event in enumerate(events, start=1):
        body = {
            "sequence": event.sequence,
            "timestamp": event.timestamp,
            "action": event.action,
            "safe_payload": event.safe_payload,
            "previous_hash": event.previous_hash,
        }
        if event.sequence != expected_sequence:
            warnings.append(f"sequence_gap:{event.sequence}")
        if event.previous_hash != expected_previous:
            warnings.append(f"previous_hash_mismatch:{event.sequence}")
        if event.event_hash != hash_event_body(body):
            warnings.append(f"event_hash_mismatch:{event.sequence}")
        expected_previous = event.event_hash

    return warnings


if __name__ == "__main__":
    first = create_event(
        sequence=1,
        timestamp="2026-05-05T12:00:00Z",
        action="import_ledger",
        safe_payload={"row_count": 3, "source_name": "fictional_ledger.csv"},
        previous_hash=GENESIS_HASH,
    )
    second = create_event(
        sequence=2,
        timestamp="2026-05-05T12:01:00Z",
        action="write_report",
        safe_payload={"finding_count": 2, "report_name": "summary.json"},
        previous_hash=first.event_hash,
    )
    print([asdict(event) for event in [first, second]])
    print(validate_chain([first, second]))
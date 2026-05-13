from __future__ import annotations

from dataclasses import dataclass, asdict
from decimal import Decimal
import hashlib
import json

GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class ChainRecord:
    event_id: str
    account: str
    amount: Decimal
    previous_hash: str


def canonical_payload(record: ChainRecord) -> dict[str, str]:
    return {
        "account": record.account,
        "amount": str(record.amount),
        "event_id": record.event_id,
        "previous_hash": record.previous_hash,
    }


def canonical_json(payload: dict[str, str]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def record_hash(record: ChainRecord) -> str:
    data = canonical_json(canonical_payload(record)).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def append_record(records: list[ChainRecord], event_id: str, account: str, amount: str) -> ChainRecord:
    previous = record_hash(records[-1]) if records else GENESIS_HASH
    return ChainRecord(
        event_id=event_id,
        account=account.strip().upper(),
        amount=Decimal(amount).quantize(Decimal("0.01")),
        previous_hash=previous,
    )


def verify_chain(records: list[ChainRecord]) -> list[str]:
    problems: list[str] = []
    expected_previous = GENESIS_HASH
    seen: set[str] = set()
    for index, record in enumerate(records, start=1):
        if record.event_id in seen:
            problems.append(f"record {index}: duplicate event ID {record.event_id}")
        if record.previous_hash != expected_previous:
            problems.append(f"record {index}: previous hash mismatch")
        seen.add(record.event_id)
        expected_previous = record_hash(record)
    return problems


records: list[ChainRecord] = []
records.append(append_record(records, "EVT-0001", "cash", "100.00"))
records.append(append_record(records, "EVT-0002", "cash", "-20.00"))

print(asdict(records[1]))
print(verify_chain(records))
from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import re
import shutil
import unittest

GENESIS_HASH = "0" * 64
MONEY_PLACES = Decimal("0.01")
EVENT_ID_RE = re.compile(r"^EVT-[0-9]{4}$")


@dataclass(frozen=True)
class LedgerEvent:
    event_id: str
    kind: str
    account: str
    amount: Decimal
    reason: str
    previous_hash: str
    corrects_event_id: str | None = None


def parse_money(raw: object, field: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not contain currency formatting")
    try:
        amount = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if amount == Decimal("0.00"):
        raise ValueError(f"{field} cannot be zero")
    return amount


def parse_event_id(raw: object, field: str = "event_id") -> str:
    if not isinstance(raw, str):
        raise ValueError(f"{field} must be text")
    clean = raw.strip().upper()
    if not EVENT_ID_RE.fullmatch(clean):
        raise ValueError(f"{field} must look like EVT-0001")
    return clean


def parse_previous_hash(raw: object) -> str:
    if not isinstance(raw, str) or not re.fullmatch(r"[0-9a-f]{64}", raw):
        raise ValueError("previous_hash must be a lowercase SHA-256 hex digest")
    return raw


def parse_event_payload(payload: object) -> LedgerEvent:
    if not isinstance(payload, dict):
        raise ValueError("event must be a JSON object")
    kind = payload.get("kind")
    if not isinstance(kind, str):
        raise ValueError("kind must be text")
    clean_kind = kind.strip().lower()
    if clean_kind not in {"transaction", "correction"}:
        raise ValueError("kind must be transaction or correction")
    reason = payload.get("reason")
    if not isinstance(reason, str) or len(reason.strip()) < 8:
        raise ValueError("reason must explain the event")
    corrects = payload.get("corrects_event_id")
    target = parse_event_id(corrects, "corrects_event_id") if corrects is not None else None
    if clean_kind == "correction" and target is None:
        raise ValueError("corrections must point to an event")
    if clean_kind == "transaction" and target is not None:
        raise ValueError("transactions should not correct another event")
    account = payload.get("account")
    if not isinstance(account, str) or account.strip().upper() not in {"CASH", "CARD", "SAVINGS", "FEES"}:
        raise ValueError("account must be CASH, CARD, SAVINGS, or FEES")
    return LedgerEvent(
        event_id=parse_event_id(payload.get("event_id")),
        kind=clean_kind,
        account=account.strip().upper(),
        amount=parse_money(payload.get("amount"), "amount"),
        reason=reason.strip(),
        previous_hash=parse_previous_hash(payload.get("previous_hash")),
        corrects_event_id=target,
    )


def canonical_event_payload(event: LedgerEvent) -> dict[str, str | None]:
    return {
        "account": event.account,
        "amount": str(event.amount),
        "corrects_event_id": event.corrects_event_id,
        "event_id": event.event_id,
        "kind": event.kind,
        "previous_hash": event.previous_hash,
        "reason": event.reason,
    }


def canonical_json(payload: dict[str, object]) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"))


def event_hash(event: LedgerEvent) -> str:
    data = canonical_json(canonical_event_payload(event)).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def event_to_json_line(event: LedgerEvent) -> str:
    return json.dumps(canonical_event_payload(event), sort_keys=True)


def load_events(path: Path) -> list[LedgerEvent]:
    if not path.exists():
        return []
    events: list[LedgerEvent] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            events.append(parse_event_payload(json.loads(line)))
        except (json.JSONDecodeError, ValueError) as exc:
            raise ValueError(f"line {line_number}: {exc}") from exc
    return events


def verify_chain(events: list[LedgerEvent]) -> list[str]:
    warnings: list[str] = []
    expected_previous = GENESIS_HASH
    seen: set[str] = set()
    for index, event in enumerate(events, start=1):
        if event.event_id in seen:
            warnings.append(f"line {index}: duplicate event ID {event.event_id}")
        if event.previous_hash != expected_previous:
            warnings.append(f"line {index}: previous hash mismatch for {event.event_id}")
        if event.kind == "correction" and event.corrects_event_id not in seen:
            warnings.append(f"line {index}: correction target not found before {event.event_id}")
        seen.add(event.event_id)
        expected_previous = event_hash(event)
    return warnings


def append_event(path: Path, payload: dict[str, object]) -> LedgerEvent:
    existing = load_events(path)
    previous_hash = event_hash(existing[-1]) if existing else GENESIS_HASH
    payload_with_hash = dict(payload)
    payload_with_hash["previous_hash"] = previous_hash
    event = parse_event_payload(payload_with_hash)
    existing_ids = {item.event_id for item in existing}
    if event.event_id in existing_ids:
        raise ValueError(f"duplicate event ID: {event.event_id}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as file:
        file.write(event_to_json_line(event) + "\n")
    return event


def replay_balances(events: list[LedgerEvent]) -> dict[str, str]:
    balances: dict[str, Decimal] = {}
    seen: set[str] = set()
    for event in events:
        if event.event_id in seen:
            raise ValueError(f"duplicate event ID: {event.event_id}")
        seen.add(event.event_id)
        balances[event.account] = balances.get(event.account, Decimal("0.00")) + event.amount
    return {account: str(balance.quantize(MONEY_PLACES)) for account, balance in sorted(balances.items())}


def mask_owner(owner: str) -> str:
    clean = owner.strip()
    if len(clean) < 2:
        return "redacted"
    return f"{clean[0]}***{clean[-1]}"


def build_report(owner: str, events: list[LedgerEvent]) -> dict[str, object]:
    warnings = verify_chain(events)
    return {
        "metadata": {
            "owner": mask_owner(owner),
            "purpose": "educational fictional change-tracked ledger",
            "limitations": "tamper-evident only; not legal, tax, banking, accounting, or compliance advice",
        },
        "summary": {
            "event_count": len(events),
            "correction_count": sum(1 for event in events if event.kind == "correction"),
            "balances": replay_balances(events),
            "warnings": warnings,
        },
    }


def write_report(log_path: Path, report_path: Path, owner: str) -> dict[str, object]:
    events = load_events(log_path)
    report = build_report(owner, events)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage a fictional change-tracked ledger.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="append a fictional ledger event")
    add_parser.add_argument("--log", required=True, type=Path)
    add_parser.add_argument("--event-id", required=True)
    add_parser.add_argument("--kind", required=True, choices=["transaction", "correction"])
    add_parser.add_argument("--account", required=True)
    add_parser.add_argument("--amount", required=True)
    add_parser.add_argument("--reason", required=True)
    add_parser.add_argument("--corrects-event-id")

    report_parser = subparsers.add_parser("report", help="write a minimized audit report")
    report_parser.add_argument("--log", required=True, type=Path)
    report_parser.add_argument("--output", required=True, type=Path)
    report_parser.add_argument("--owner", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "add":
        event = append_event(
            args.log,
            {
                "event_id": args.event_id,
                "kind": args.kind,
                "account": args.account,
                "amount": args.amount,
                "reason": args.reason,
                "corrects_event_id": args.corrects_event_id,
            },
        )
        print(f"appended {event.event_id} to {args.log}")
        return 0
    report = write_report(args.log, args.output, args.owner)
    print(f"wrote report with {report['summary']['event_count']} events to {args.output}")
    return 0


class ChangeTrackedLedgerTests(unittest.TestCase):
    def test_appends_replays_and_masks_report(self) -> None:
        workspace = Path(".verification-temp") / "change-tracked-ledger-capstone"
        if workspace.exists():
            shutil.rmtree(workspace)
        workspace.mkdir(parents=True)
        log_path = workspace / "ledger.jsonl"
        report_path = workspace / "report.json"

        append_event(
            log_path,
            {
                "event_id": "EVT-0001",
                "kind": "transaction",
                "account": "CASH",
                "amount": "100.00",
                "reason": "fictional client payment",
            },
        )
        append_event(
            log_path,
            {
                "event_id": "EVT-0002",
                "kind": "transaction",
                "account": "FEES",
                "amount": "-10.00",
                "reason": "fictional processing fee",
            },
        )
        append_event(
            log_path,
            {
                "event_id": "EVT-0003",
                "kind": "correction",
                "account": "FEES",
                "amount": "2.00",
                "reason": "corrects overstated fee",
                "corrects_event_id": "EVT-0002",
            },
        )

        report = write_report(log_path, report_path, "Riley Stone")
        report_text = report_path.read_text(encoding="utf-8")

        self.assertEqual(report["metadata"]["owner"], "R***e")
        self.assertEqual(report["summary"]["balances"], {"CASH": "100.00", "FEES": "-8.00"})
        self.assertEqual(report["summary"]["correction_count"], 1)
        self.assertEqual(report["summary"]["warnings"], [])
        self.assertNotIn("Riley Stone", report_text)
        self.assertIn("tamper-evident only", report["metadata"]["limitations"])

    def test_tampered_previous_hash_is_reported(self) -> None:
        first = parse_event_payload(
            {
                "event_id": "EVT-0001",
                "kind": "transaction",
                "account": "CASH",
                "amount": "10.00",
                "reason": "fictional seed event",
                "previous_hash": GENESIS_HASH,
            }
        )
        tampered = parse_event_payload(
            {
                "event_id": "EVT-0002",
                "kind": "transaction",
                "account": "CASH",
                "amount": "1.00",
                "reason": "fictional followup",
                "previous_hash": GENESIS_HASH,
            }
        )

        warnings = verify_chain([first, tampered])

        self.assertEqual(warnings, ["line 2: previous hash mismatch for EVT-0002"])

    def test_correction_must_point_backward(self) -> None:
        correction = parse_event_payload(
            {
                "event_id": "EVT-0002",
                "kind": "correction",
                "account": "CASH",
                "amount": "-1.00",
                "reason": "missing prior event",
                "corrects_event_id": "EVT-0001",
                "previous_hash": GENESIS_HASH,
            }
        )

        self.assertEqual(
            verify_chain([correction]),
            ["line 1: correction target not found before EVT-0002"],
        )


if __name__ == "__main__":
    unittest.main()
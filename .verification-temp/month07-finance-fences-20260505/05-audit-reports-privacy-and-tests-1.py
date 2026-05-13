from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import json
import unittest

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    account: str
    amount: Decimal
    previous_hash_ok: bool


def replay_balances(events: list[AuditEvent]) -> dict[str, str]:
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


def build_audit_report(owner: str, events: list[AuditEvent]) -> dict[str, object]:
    warnings = [
        f"{event.event_id}: previous hash check failed"
        for event in events
        if not event.previous_hash_ok
    ]
    return {
        "metadata": {
            "owner": mask_owner(owner),
            "purpose": "educational fictional audit review",
            "limitations": "not legal, tax, banking, accounting, or compliance advice",
        },
        "summary": {
            "event_count": len(events),
            "balances": replay_balances(events),
            "warnings": warnings,
        },
    }


class AuditReportTests(unittest.TestCase):
    def test_report_masks_owner_and_keeps_balances(self) -> None:
        events = [
            AuditEvent("EVT-0001", "CASH", Decimal("100.00"), True),
            AuditEvent("EVT-0002", "CASH", Decimal("-25.00"), True),
        ]

        report = build_audit_report("Riley Stone", events)
        report_text = json.dumps(report)

        self.assertEqual(report["metadata"]["owner"], "R***e")
        self.assertEqual(report["summary"]["balances"]["CASH"], "75.00")
        self.assertNotIn("Riley Stone", report_text)
        self.assertIn("not legal", report["metadata"]["limitations"])

    def test_broken_hash_warning_is_visible(self) -> None:
        report = build_audit_report("Ava", [AuditEvent("EVT-0009", "CASH", Decimal("1.00"), False)])

        self.assertEqual(report["summary"]["warnings"], ["EVT-0009: previous hash check failed"])

    def test_duplicate_ids_fail_before_report(self) -> None:
        events = [
            AuditEvent("EVT-0001", "CASH", Decimal("10.00"), True),
            AuditEvent("EVT-0001", "CARD", Decimal("-10.00"), True),
        ]

        with self.assertRaises(ValueError):
            build_audit_report("Riley Stone", events)


if __name__ == "__main__":
    unittest.main()
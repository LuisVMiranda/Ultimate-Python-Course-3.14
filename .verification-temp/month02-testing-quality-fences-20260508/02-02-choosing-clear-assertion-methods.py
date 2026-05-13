from __future__ import annotations

from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class TicketView:
    code: str
    status: str
    owner: str


def build_ticket_view(ticket_id: int, status: str, owner: str) -> TicketView:
    if ticket_id < 1:
        raise ValueError("ticket id must be positive")
    cleaned_status = status.strip().title()
    if cleaned_status not in {"Open", "Waiting", "Closed"}:
        raise ValueError("status must be Open, Waiting, or Closed")
    cleaned_owner = owner.strip()
    if not cleaned_owner:
        raise ValueError("owner is required")
    return TicketView(code=f"TICKET-{ticket_id:04d}", status=cleaned_status, owner=cleaned_owner)


class TicketViewAssertionTests(unittest.TestCase):
    def test_builds_expected_ticket_view(self) -> None:
        view = build_ticket_view(12, " open ", "Avery")

        self.assertEqual(view.status, "Open")
        self.assertIn(view.status, {"Open", "Waiting", "Closed"})
        self.assertStartsWith(view.code, "TICKET-")
        self.assertEndsWith(view.code, "0012")
        self.assertHasAttr(view, "owner")

    def test_rejects_missing_owner(self) -> None:
        with self.assertRaises(ValueError):
            build_ticket_view(12, "Open", "   ")


if __name__ == "__main__":
    unittest.main()

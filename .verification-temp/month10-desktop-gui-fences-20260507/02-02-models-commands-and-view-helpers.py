from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Ticket:
    ticket_id: int
    customer: str
    summary: str
    status: str = "new"


def mark_reviewed(ticket: Ticket) -> Ticket:
    if ticket.status == "closed":
        raise ValueError("Closed tickets cannot be reviewed again.")
    return replace(ticket, status="reviewed")


def format_ticket_row(ticket: Ticket) -> tuple[str, str, str]:
    badge = {
        "new": "Needs review",
        "reviewed": "Ready for work",
        "closed": "Closed",
    }.get(ticket.status, "Unknown")
    return (str(ticket.ticket_id), ticket.customer, badge)


class TicketCommandTests(unittest.TestCase):
    def test_mark_reviewed_returns_new_ticket(self) -> None:
        ticket = Ticket(101, "Nia Park", "Cannot sign in")
        reviewed = mark_reviewed(ticket)

        self.assertEqual(reviewed.status, "reviewed")
        self.assertEqual(ticket.status, "new")

    def test_closed_ticket_is_rejected(self) -> None:
        ticket = Ticket(102, "Omar Diaz", "Old request", "closed")
        with self.assertRaises(ValueError):
            mark_reviewed(ticket)

    def test_format_ticket_row_is_display_ready(self) -> None:
        row = format_ticket_row(Ticket(103, "Iris Wu", "Laptop setup", "reviewed"))
        self.assertEqual(row, ("103", "Iris Wu", "Ready for work"))


if __name__ == "__main__":
    unittest.main()

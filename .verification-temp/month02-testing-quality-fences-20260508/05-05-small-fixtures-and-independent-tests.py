from __future__ import annotations

from dataclasses import dataclass
import unittest


@dataclass
class Ticket:
    code: str
    status: str


class TicketQueue:
    def __init__(self, tickets: list[Ticket]) -> None:
        self._tickets = list(tickets)

    def count_by_status(self, status: str) -> int:
        cleaned_status = status.strip().title()
        return sum(1 for ticket in self._tickets if ticket.status == cleaned_status)

    def close_ticket(self, code: str) -> None:
        for ticket in self._tickets:
            if ticket.code == code:
                ticket.status = "Closed"
                return
        raise ValueError("ticket code was not found")


class TicketQueueTests(unittest.TestCase):
    def setUp(self) -> None:
        self.queue = TicketQueue(
            [
                Ticket("TICKET-0001", "Open"),
                Ticket("TICKET-0002", "Waiting"),
                Ticket("TICKET-0003", "Open"),
            ]
        )

    def test_counts_open_tickets(self) -> None:
        self.assertEqual(self.queue.count_by_status("open"), 2)

    def test_closes_one_ticket_without_affecting_other_tests(self) -> None:
        self.queue.close_ticket("TICKET-0001")

        self.assertEqual(self.queue.count_by_status("Open"), 1)
        self.assertEqual(self.queue.count_by_status("Closed"), 1)

    def test_unknown_ticket_code_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.queue.close_ticket("TICKET-9999")


if __name__ == "__main__":
    unittest.main()

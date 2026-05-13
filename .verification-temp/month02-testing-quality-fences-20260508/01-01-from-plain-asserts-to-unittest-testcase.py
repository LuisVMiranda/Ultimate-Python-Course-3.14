from __future__ import annotations

import unittest


def format_ticket_label(ticket_id: int, priority: str) -> str:
    if ticket_id < 1:
        raise ValueError("ticket id must be positive")
    cleaned_priority = priority.strip().title()
    if cleaned_priority not in {"Low", "Normal", "High"}:
        raise ValueError("priority must be Low, Normal, or High")
    return f"TICKET-{ticket_id:04d} | {cleaned_priority}"


class TicketLabelTests(unittest.TestCase):
    def test_formats_valid_ticket_label(self) -> None:
        self.assertEqual(format_ticket_label(42, " high "), "TICKET-0042 | High")

    def test_rejects_zero_ticket_id(self) -> None:
        with self.assertRaises(ValueError):
            format_ticket_label(0, "Normal")

    def test_rejects_unknown_priority(self) -> None:
        with self.assertRaises(ValueError):
            format_ticket_label(7, "Emergency")


if __name__ == "__main__":
    unittest.main()

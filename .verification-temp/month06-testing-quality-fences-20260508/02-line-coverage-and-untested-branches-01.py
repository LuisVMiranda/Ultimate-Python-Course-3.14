from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    minutes_waiting: int
    customer_tier: str
    has_security_keyword: bool


def classify_ticket(ticket: Ticket) -> str:
    if ticket.minutes_waiting < 0:
        raise ValueError("minutes_waiting cannot be negative")
    if ticket.has_security_keyword:
        return "security-review"
    if ticket.customer_tier == "enterprise" and ticket.minutes_waiting >= 30:
        return "urgent"
    if ticket.minutes_waiting >= 120:
        return "aged"
    return "normal"


def test_security_keyword_wins() -> None:
    ticket = Ticket("T-1", 5, "standard", True)

    assert classify_ticket(ticket) == "security-review"


def test_enterprise_waiting_ticket_is_urgent() -> None:
    ticket = Ticket("T-2", 45, "enterprise", False)

    assert classify_ticket(ticket) == "urgent"


def test_standard_ticket_defaults_to_normal() -> None:
    ticket = Ticket("T-3", 20, "standard", False)

    assert classify_ticket(ticket) == "normal"

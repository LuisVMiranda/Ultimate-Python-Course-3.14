from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str = "new"
    priority: str = "normal"
    customer_visible: bool = True


def ticket_for_test(**overrides: object) -> Ticket:
    base = Ticket(ticket_id="T-100")
    return replace(base, **overrides)


def should_notify_customer(ticket: Ticket) -> bool:
    status = ticket.status.strip().lower()
    priority = ticket.priority.strip().lower()
    if not ticket.customer_visible:
        return False
    if status in {"resolved", "internal"}:
        return False
    return priority in {"high", "urgent"}


def test_high_priority_open_ticket_notifies_customer() -> None:
    ticket = ticket_for_test(priority=" HIGH ")

    assert should_notify_customer(ticket) is True


def test_internal_ticket_does_not_notify_customer() -> None:
    ticket = ticket_for_test(status="internal", priority="urgent")

    assert should_notify_customer(ticket) is False


def test_hidden_ticket_does_not_notify_customer() -> None:
    ticket = ticket_for_test(customer_visible=False, priority="urgent")

    assert should_notify_customer(ticket) is False


def test_normal_priority_open_ticket_does_not_notify_customer() -> None:
    ticket = ticket_for_test(priority="normal")

    assert should_notify_customer(ticket) is False


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))

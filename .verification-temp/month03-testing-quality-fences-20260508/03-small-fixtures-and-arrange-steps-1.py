from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pytest


@dataclass
class SupportTicket:
    code: str
    category: str
    tags: list[str]


def add_tag(ticket: SupportTicket, raw_tag: str) -> None:
    cleaned = raw_tag.strip().lower()
    if not cleaned:
        raise ValueError("tag is required")
    if cleaned not in ticket.tags:
        ticket.tags.append(cleaned)


def summarize_ticket(ticket: SupportTicket) -> str:
    tags = ", ".join(sorted(ticket.tags)) if ticket.tags else "no tags"
    return f"{ticket.code} [{ticket.category}] - {tags}"


@pytest.fixture
def make_ticket() -> Callable[..., SupportTicket]:
    def factory(
        code: str = "TICKET-100",
        category: str = "billing",
        tags: list[str] | None = None,
    ) -> SupportTicket:
        return SupportTicket(code=code, category=category, tags=list(tags or []))

    return factory


def test_adds_clean_tag(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket(tags=["new"])

    add_tag(ticket, " Follow-Up ")

    assert ticket.tags == ["new", "follow-up"]


def test_does_not_duplicate_existing_tag(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket(tags=["urgent"])

    add_tag(ticket, "urgent")

    assert ticket.tags == ["urgent"]


def test_rejects_blank_tag(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket()

    with pytest.raises(ValueError, match="tag is required"):
        add_tag(ticket, "  ")


def test_summarizes_ticket_with_sorted_tags(make_ticket: Callable[..., SupportTicket]) -> None:
    ticket = make_ticket(code="TICKET-200", category="technical", tags=["vip", "callback"])

    assert summarize_ticket(ticket) == "TICKET-200 [technical] - callback, vip"


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
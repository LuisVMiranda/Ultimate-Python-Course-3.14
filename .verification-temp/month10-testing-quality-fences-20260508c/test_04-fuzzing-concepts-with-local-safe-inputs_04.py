from __future__ import annotations

from dataclasses import dataclass

from hypothesis import given, strategies as st


ALLOWED_PRIORITIES = {"low", "normal", "high", "urgent"}


@dataclass(frozen=True)
class ParsedTicket:
    priority: str
    title: str


def parse_ticket_line(line: str) -> ParsedTicket:
    if len(line) > 120:
        raise ValueError("ticket line is too long")
    if ":" not in line:
        raise ValueError("ticket line must contain ':'")

    raw_priority, raw_title = line.split(":", maxsplit=1)
    priority = raw_priority.strip().lower()
    title = " ".join(raw_title.split())

    if priority not in ALLOWED_PRIORITIES:
        raise ValueError("unknown priority")
    if not title:
        raise ValueError("ticket title is required")

    return ParsedTicket(priority=priority, title=title)


@given(st.text(max_size=160))
def test_ticket_parser_accepts_or_rejects_cleanly(line: str) -> None:
    try:
        parsed = parse_ticket_line(line)
    except ValueError as error:
        assert str(error) in {
            "ticket line is too long",
            "ticket line must contain ':'",
            "unknown priority",
            "ticket title is required",
        }
    else:
        assert parsed.priority in ALLOWED_PRIORITIES
        assert parsed.title
        assert parsed.title == parsed.title.strip()
        assert len(parsed.title) <= 120
from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    priority: str
    public_title: str
    private_note: str = ""


ALLOWED_STATUSES = {"new", "in-progress", "blocked", "resolved"}
PRIORITY_WEIGHT = {"urgent": 0, "high": 1, "normal": 2, "low": 3}


def normalize_status(raw_status: str) -> str:
    normalized = raw_status.strip().lower().replace(" ", "-")
    if not normalized:
        raise ValueError("status is required")
    if normalized not in ALLOWED_STATUSES:
        raise ValueError("status is not recognized")
    return normalized


def normalize_priority(raw_priority: str) -> str:
    normalized = raw_priority.strip().lower()
    if normalized not in PRIORITY_WEIGHT:
        raise ValueError("priority is not recognized")
    return normalized


def validate_ticket(ticket: Ticket) -> None:
    if not ticket.ticket_id.strip():
        raise ValueError("ticket_id is required")
    if not ticket.public_title.strip():
        raise ValueError("public_title is required")
    normalize_status(ticket.status)
    normalize_priority(ticket.priority)


def public_summary(ticket: Ticket) -> str:
    validate_ticket(ticket)
    status = normalize_status(ticket.status)
    priority = normalize_priority(ticket.priority)
    title = ticket.public_title.strip()
    return f"{ticket.ticket_id.strip()} | {priority} | {status} | {title}"


def build_public_report(tickets: list[Ticket]) -> list[str]:
    for ticket in tickets:
        validate_ticket(ticket)

    ordered = sorted(
        tickets,
        key=lambda item: (
            PRIORITY_WEIGHT[normalize_priority(item.priority)],
            item.ticket_id.strip(),
        ),
    )
    return [public_summary(ticket) for ticket in ordered]


def demo_tickets() -> list[Ticket]:
    return [
        Ticket("T-300", " In Progress ", "High", "Checkout cannot finish", "Card token visible"),
        Ticket("T-301", "new", "urgent", "Login page error"),
        Ticket("T-302", "resolved", "low", "Typo in help text"),
    ]


def run_demo() -> int:
    for line in build_public_report(demo_tickets()):
        print(line)
    return 0


def test_regression_blank_status_is_rejected() -> None:
    import pytest

    ticket = Ticket("T-400", "   ", "normal", "Blank status bug")

    with pytest.raises(ValueError, match="status is required"):
        public_summary(ticket)


def test_regression_status_spacing_and_case_are_normalized() -> None:
    ticket = Ticket("T-401", " In Progress ", "normal", "Spacing bug")

    assert public_summary(ticket) == "T-401 | normal | in-progress | Spacing bug"


def test_regression_private_note_never_appears_in_public_report() -> None:
    ticket = Ticket("T-402", "new", "urgent", "Public title", "secret customer detail")

    report = build_public_report([ticket])

    assert report == ["T-402 | urgent | new | Public title"]
    assert "secret customer detail" not in "\n".join(report)


def test_regression_priority_sorting_is_stable_and_normalized() -> None:
    tickets = [
        Ticket("T-404", "new", "LOW", "Low priority"),
        Ticket("T-403", "new", " urgent ", "Urgent priority"),
        Ticket("T-405", "new", "normal", "Normal priority"),
    ]

    assert build_public_report(tickets) == [
        "T-403 | urgent | new | Urgent priority",
        "T-405 | normal | new | Normal priority",
        "T-404 | low | new | Low priority",
    ]


def test_regression_empty_report_is_allowed() -> None:
    assert build_public_report([]) == []


def test_regression_missing_public_title_is_rejected() -> None:
    import pytest

    ticket = Ticket("T-406", "new", "normal", "   ")

    with pytest.raises(ValueError, match="public_title"):
        public_summary(ticket)


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Regression suite capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())

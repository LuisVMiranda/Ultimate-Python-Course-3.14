from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    minutes_waiting: int
    tier: str
    summary: str
    has_private_data: bool = False


def score_ticket(ticket: Ticket) -> str:
    if not ticket.ticket_id:
        raise ValueError("ticket_id is required")
    if ticket.minutes_waiting < 0:
        raise ValueError("minutes_waiting cannot be negative")
    if ticket.has_private_data:
        return "privacy-review"
    if ticket.tier == "enterprise" and ticket.minutes_waiting >= 30:
        return "urgent"
    if ticket.minutes_waiting >= 120:
        return "aged"
    return "normal"


def redact_summary(ticket: Ticket) -> str:
    summary = ticket.summary.strip()
    if not summary:
        return "(no summary)"
    if ticket.has_private_data:
        return "[redacted private summary]"
    return summary


def build_triage_report(tickets: list[Ticket]) -> list[str]:
    report: list[str] = []
    for ticket in tickets:
        lane = score_ticket(ticket)
        safe_summary = redact_summary(ticket)
        report.append(f"{ticket.ticket_id} | {lane} | {safe_summary}")
    return report


def demo_tickets() -> list[Ticket]:
    return [
        Ticket("T-100", 45, "enterprise", "Checkout outage"),
        Ticket("T-101", 10, "standard", "Account email visible", True),
        Ticket("T-102", 150, "standard", "Waiting on callback"),
    ]


def run_demo() -> int:
    for line in build_triage_report(demo_tickets()):
        print(line)
    return 0


def test_report_includes_lanes_and_safe_summaries() -> None:
    tickets = [
        Ticket("T-1", 45, "enterprise", "Checkout outage"),
        Ticket("T-2", 10, "standard", "Customer phone included", True),
    ]

    report = build_triage_report(tickets)

    assert report == [
        "T-1 | urgent | Checkout outage",
        "T-2 | privacy-review | [redacted private summary]",
    ]


def test_scores_aged_standard_ticket() -> None:
    ticket = Ticket("T-3", 120, "standard", "Old callback")

    assert score_ticket(ticket) == "aged"


def test_scores_normal_ticket() -> None:
    ticket = Ticket("T-4", 20, "standard", "Short wait")

    assert score_ticket(ticket) == "normal"


def test_rejects_missing_ticket_id() -> None:
    import pytest

    with pytest.raises(ValueError, match="ticket_id"):
        score_ticket(Ticket("", 10, "standard", "Missing id"))


def test_rejects_negative_wait_time() -> None:
    import pytest

    with pytest.raises(ValueError, match="negative"):
        score_ticket(Ticket("T-5", -1, "standard", "Impossible wait"))


def test_empty_summary_gets_placeholder() -> None:
    ticket = Ticket("T-6", 5, "standard", "   ")

    assert redact_summary(ticket) == "(no summary)"


def test_empty_report_is_empty_list() -> None:
    assert build_triage_report([]) == []


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Coverage-guided triage capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())

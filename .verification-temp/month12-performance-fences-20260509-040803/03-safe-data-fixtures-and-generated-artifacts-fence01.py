from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    priority: str
    team: str


ALLOWED_STATUSES = {"new", "triaged", "waiting", "resolved"}
ALLOWED_PRIORITIES = {"low", "normal", "high"}


def validate_ticket(ticket: Ticket) -> None:
    if not ticket.ticket_id.startswith("TICKET-"):
        raise ValueError("ticket_id must use the fictional TICKET- prefix")
    if ticket.status not in ALLOWED_STATUSES:
        raise ValueError(f"unsupported status: {ticket.status}")
    if ticket.priority not in ALLOWED_PRIORITIES:
        raise ValueError(f"unsupported priority: {ticket.priority}")
    if not ticket.team:
        raise ValueError("team is required")


def build_fixture(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = tuple(sorted(ALLOWED_STATUSES))
    priorities = tuple(sorted(ALLOWED_PRIORITIES))
    teams = ("platform", "billing", "support")
    tickets = [
        Ticket(
            ticket_id=f"TICKET-{number:04d}",
            status=statuses[number % len(statuses)],
            priority=priorities[number % len(priorities)],
            team=teams[number % len(teams)],
        )
        for number in range(count)
    ]
    for ticket in tickets:
        validate_ticket(ticket)
    return tickets


def safe_generated_path(path: Path) -> Path:
    root = Path("generated").resolve()
    resolved = path.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("generated artifacts must stay under generated/")
    return resolved


if __name__ == "__main__":
    print(build_fixture(3))
    print(safe_generated_path(Path("generated/month12-concurrent-toolkit/report.json")))
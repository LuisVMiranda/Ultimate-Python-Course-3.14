from __future__ import annotations

import tracemalloc
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    owner: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            owner=f"agent-{number % 5}",
        )
        for number in range(count)
    ]


def build_status_index(tickets: list[Ticket]) -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for ticket in tickets:
        index.setdefault(ticket.status, []).append(ticket.ticket_id)
    return index


def trace_status_index(ticket_count: int) -> str:
    tracemalloc.start()
    before = tracemalloc.take_snapshot()
    tickets = build_tickets(ticket_count)
    index = build_status_index(tickets)
    current, peak = tracemalloc.get_traced_memory()
    after = tracemalloc.take_snapshot()
    tracemalloc.stop()

    differences = after.compare_to(before, "lineno")
    top_lines = [str(stat) for stat in differences[:3]]
    return "\n".join(
        [
            f"tickets={len(tickets)}",
            f"statuses={sorted(index)}",
            f"current_traced_bytes={current}",
            f"peak_traced_bytes={peak}",
            "Top allocation differences:",
            *top_lines,
        ]
    )


def main() -> None:
    print(trace_status_index(2_000))


if __name__ == "__main__":
    main()
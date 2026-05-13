from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(ticket_id=f"TICKET-{number:05d}", status=statuses[number % len(statuses)])
        for number in range(count)
    ]


def summarize_statuses(tickets: list[Ticket]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ticket in tickets:
        counts[ticket.status] = counts.get(ticket.status, 0) + 1
    return counts


def measure_once(ticket_count: int) -> int:
    tickets = build_tickets(ticket_count)
    started_ns = perf_counter_ns()
    summary = summarize_statuses(tickets)
    elapsed_ns = perf_counter_ns() - started_ns
    if sum(summary.values()) != ticket_count:
        raise AssertionError("summary lost tickets")
    return elapsed_ns


def main() -> None:
    elapsed_ns = measure_once(10_000)
    print(f"Local timing for fictional workload: {elapsed_ns:,} ns")
    print("Limit: one run is a smoke measurement, not a benchmark verdict.")


if __name__ == "__main__":
    main()

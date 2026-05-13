from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    minutes_open: int


@dataclass(frozen=True)
class Baseline:
    ticket_count: int
    seconds: float
    summary: dict[str, int]


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            minutes_open=15 + (number % 240),
        )
        for number in range(count)
    ]


def summarize_by_status(tickets: list[Ticket]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for ticket in tickets:
        summary[ticket.status] = summary.get(ticket.status, 0) + 1
    return summary


def measure_baseline(ticket_count: int) -> Baseline:
    tickets = build_tickets(ticket_count)
    started = perf_counter()
    summary = summarize_by_status(tickets)
    elapsed = perf_counter() - started
    return Baseline(ticket_count=ticket_count, seconds=elapsed, summary=summary)


def main() -> None:
    baseline = measure_baseline(5_000)
    print(f"tickets={baseline.ticket_count}")
    print(f"seconds={baseline.seconds:.6f}")
    print(f"summary={baseline.summary}")
    print("Limit: this local baseline is evidence, not a universal promise.")


if __name__ == "__main__":
    main()
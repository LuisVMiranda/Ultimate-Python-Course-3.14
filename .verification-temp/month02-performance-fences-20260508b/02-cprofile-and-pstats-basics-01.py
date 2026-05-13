from __future__ import annotations

import cProfile
import io
import pstats
from dataclasses import dataclass
from pstats import SortKey


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(ticket_id=f"TICKET-{number:05d}", status=statuses[number % 4])
        for number in range(count)
    ]


def normalize_status(status: str) -> str:
    return status.strip().lower().replace(" ", "-")


def build_report(tickets: list[Ticket]) -> str:
    counts: dict[str, int] = {}
    for ticket in tickets:
        status = normalize_status(ticket.status)
        counts[status] = counts.get(status, 0) + 1
    return "\n".join(f"{status}: {count}" for status, count in sorted(counts.items()))


def profile_report(ticket_count: int) -> str:
    tickets = build_tickets(ticket_count)
    profiler = cProfile.Profile()
    profiler.enable()
    report = build_report(tickets)
    profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats(SortKey.CUMULATIVE).print_stats(8)
    return report + "\n\nPROFILE\n" + stream.getvalue()


def main() -> None:
    print(profile_report(3_000))


if __name__ == "__main__":
    main()
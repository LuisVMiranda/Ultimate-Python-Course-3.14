from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str


class SafeStatusSummary:
    def __init__(self) -> None:
        self._counts: Counter[str] = Counter()
        self._lock = Lock()

    def add_counts(self, counts: Counter[str]) -> None:
        with self._lock:
            self._counts.update(counts)

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return dict(self._counts)


def summarize_chunk(tickets: list[Ticket]) -> Counter[str]:
    local_counts: Counter[str] = Counter()
    for ticket in tickets:
        if not ticket.status.strip():
            raise ValueError(f"ticket {ticket.ticket_id} has a blank status")
        local_counts[ticket.status.lower()] += 1
    return local_counts


def chunk_items(items: list[Ticket], size: int) -> list[list[Ticket]]:
    if size <= 0:
        raise ValueError("size must be positive")
    return [items[index : index + size] for index in range(0, len(items), size)]


def summarize_tickets(tickets: list[Ticket], workers: int = 2) -> dict[str, int]:
    if workers < 1:
        raise ValueError("workers must be at least 1")

    summary = SafeStatusSummary()
    chunks = chunk_items(tickets, size=2)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for counts in executor.map(summarize_chunk, chunks):
            summary.add_counts(counts)
    return summary.snapshot()


def main() -> None:
    tickets = [
        Ticket("T-100", "open"),
        Ticket("T-101", "closed"),
        Ticket("T-102", "open"),
        Ticket("T-103", "blocked"),
    ]
    print(summarize_tickets(tickets))


if __name__ == "__main__":
    main()
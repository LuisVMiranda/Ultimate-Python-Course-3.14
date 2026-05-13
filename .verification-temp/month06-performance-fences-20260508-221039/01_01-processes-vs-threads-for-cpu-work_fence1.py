from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from os import process_cpu_count


@dataclass(frozen=True)
class TicketBatch:
    batch_id: str
    ticket_ids: tuple[str, ...]


def score_ticket(ticket_id: str) -> int:
    digest = ticket_id.encode("utf-8")
    for _ in range(2_000):
        digest = sha256(digest).digest()
    return sum(digest) % 100


def score_batch(batch: TicketBatch) -> tuple[str, int]:
    total = sum(score_ticket(ticket_id) for ticket_id in batch.ticket_ids)
    return batch.batch_id, total


def build_batches() -> list[TicketBatch]:
    return [
        TicketBatch("north", tuple(f"N-{number:03d}" for number in range(12))),
        TicketBatch("south", tuple(f"S-{number:03d}" for number in range(12))),
        TicketBatch("west", tuple(f"W-{number:03d}" for number in range(12))),
    ]


def main() -> None:
    workers = min(4, process_cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(score_batch, build_batches()))

    for batch_id, total in sorted(results):
        print(f"{batch_id}: {total}")


if __name__ == "__main__":
    main()

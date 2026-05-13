from collections import deque
from dataclasses import dataclass
from time import monotonic


@dataclass(frozen=True)
class WorkItem:
    name: str
    size: int


@dataclass(frozen=True)
class ChunkReport:
    processed: tuple[str, ...]
    remaining: int
    elapsed_seconds: float


def process_one(item: WorkItem) -> str:
    if item.size < 0:
        raise ValueError("Work item size cannot be negative.")
    score = item.size * 2
    return f"{item.name}: score={score}"


def process_chunk(items: deque[WorkItem], max_items: int) -> ChunkReport:
    if max_items < 1:
        raise ValueError("max_items must be at least 1.")

    started = monotonic()
    processed: list[str] = []

    while items and len(processed) < max_items:
        processed.append(process_one(items.popleft()))

    return ChunkReport(
        processed=tuple(processed),
        remaining=len(items),
        elapsed_seconds=monotonic() - started,
    )


def demo() -> None:
    queue = deque(
        [
            WorkItem("fictional-report-a.csv", 12),
            WorkItem("fictional-report-b.csv", 8),
            WorkItem("fictional-report-c.csv", 5),
        ]
    )
    first_turn = process_chunk(queue, max_items=2)
    print(first_turn)
    second_turn = process_chunk(queue, max_items=2)
    print(second_turn)


if __name__ == "__main__":
    demo()
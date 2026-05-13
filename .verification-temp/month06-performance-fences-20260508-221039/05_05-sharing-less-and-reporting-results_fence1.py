from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from os import process_cpu_count


@dataclass(frozen=True)
class EventBatch:
    batch_id: str
    event_codes: tuple[str, ...]


@dataclass(frozen=True)
class BatchSummary:
    batch_id: str
    total_events: int
    high_priority_events: int


def summarize_batch(batch: EventBatch) -> BatchSummary:
    high_priority = sum(1 for code in batch.event_codes if code.startswith("HIGH"))
    return BatchSummary(
        batch_id=batch.batch_id,
        total_events=len(batch.event_codes),
        high_priority_events=high_priority,
    )


def build_batches() -> list[EventBatch]:
    return [
        EventBatch("window-a", ("LOW_LOGIN", "HIGH_EXPORT", "LOW_VIEW")),
        EventBatch("window-b", ("HIGH_DELETE", "HIGH_TOKEN_RESET", "LOW_VIEW")),
        EventBatch("window-c", ("LOW_LOGIN", "LOW_VIEW")),
    ]


def combine_summaries(summaries: list[BatchSummary]) -> dict[str, int]:
    return {
        "batches": len(summaries),
        "events": sum(summary.total_events for summary in summaries),
        "high_priority": sum(summary.high_priority_events for summary in summaries),
    }


def main() -> None:
    workers = min(4, process_cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=workers) as executor:
        summaries = list(executor.map(summarize_batch, build_batches()))

    totals = combine_summaries(summaries)
    print(totals)


if __name__ == "__main__":
    main()

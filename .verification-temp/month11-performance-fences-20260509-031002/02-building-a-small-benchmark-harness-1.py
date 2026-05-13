from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from statistics import median
from time import perf_counter_ns


@dataclass(frozen=True)
class BenchmarkSummary:
    name: str
    samples_ns: tuple[int, ...]
    median_ns: float
    best_ns: int
    worst_ns: int


def benchmark(
    name: str,
    operation: Callable[[], object],
    *,
    warmups: int = 2,
    samples: int = 5,
    inner_loops: int = 100,
) -> BenchmarkSummary:
    if warmups < 0 or samples <= 0 or inner_loops <= 0:
        raise ValueError("warmups must be >= 0; samples and inner_loops must be positive")

    for _ in range(warmups):
        operation()

    timings: list[int] = []
    for _ in range(samples):
        started_ns = perf_counter_ns()
        for _ in range(inner_loops):
            operation()
        elapsed_ns = perf_counter_ns() - started_ns
        timings.append(elapsed_ns // inner_loops)

    return BenchmarkSummary(
        name=name,
        samples_ns=tuple(timings),
        median_ns=median(timings),
        best_ns=min(timings),
        worst_ns=max(timings),
    )


def normalize_ticket_ids() -> tuple[str, ...]:
    raw_ids = (" ticket-001 ", "Ticket-002", "TICKET-003")
    return tuple(ticket_id.strip().upper() for ticket_id in raw_ids)


def main() -> None:
    result = benchmark("normalize-ticket-ids", normalize_ticket_ids)
    print(result)
    print("Report the sample list so reviewers can see noise.")


if __name__ == "__main__":
    main()

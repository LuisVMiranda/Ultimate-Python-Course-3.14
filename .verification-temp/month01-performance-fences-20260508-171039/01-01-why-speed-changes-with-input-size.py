from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchResult:
    found: bool
    comparisons: int


def contains_ticket(ticket_ids: list[str], target: str) -> SearchResult:
    comparisons = 0
    for ticket_id in ticket_ids:
        comparisons += 1
        if ticket_id == target:
            return SearchResult(found=True, comparisons=comparisons)
    return SearchResult(found=False, comparisons=comparisons)


def build_ticket_ids(size: int) -> list[str]:
    if size < 0:
        raise ValueError("size must not be negative")
    return [f"TICKET-{number:05d}" for number in range(size)]


def report_growth(sizes: list[int], missing_ticket: str) -> list[tuple[int, int]]:
    report: list[tuple[int, int]] = []
    for size in sizes:
        result = contains_ticket(build_ticket_ids(size), missing_ticket)
        report.append((size, result.comparisons))
    return report


def main() -> None:
    for size, comparisons in report_growth([10, 100, 1_000], "TICKET-MISSING"):
        print(f"input size={size:>5} comparisons={comparisons:>5}")


if __name__ == "__main__":
    main()

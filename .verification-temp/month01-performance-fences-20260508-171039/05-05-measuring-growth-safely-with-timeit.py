from __future__ import annotations

import timeit
from dataclasses import dataclass


@dataclass(frozen=True)
class TimingRow:
    size: int
    list_seconds: float
    set_seconds: float


def build_ids(size: int) -> list[str]:
    if size <= 0:
        raise ValueError("size must be positive")
    return [f"ID-{number:06d}" for number in range(size)]


def list_membership(ids: list[str], target: str) -> bool:
    return target in ids


def set_membership(id_lookup: set[str], target: str) -> bool:
    return target in id_lookup


def best_time(callable_under_test) -> float:
    repeats = timeit.repeat(callable_under_test, number=1_000, repeat=5)
    return min(repeats)


def compare_membership(sizes: list[int]) -> list[TimingRow]:
    rows: list[TimingRow] = []
    for size in sizes:
        ids = build_ids(size)
        lookup = set(ids)
        missing = "ID-MISSING"
        rows.append(
            TimingRow(
                size=size,
                list_seconds=best_time(lambda: list_membership(ids, missing)),
                set_seconds=best_time(lambda: set_membership(lookup, missing)),
            )
        )
    return rows


def main() -> None:
    for row in compare_membership([100, 1_000, 5_000]):
        print(
            f"size={row.size:>5} "
            f"list={row.list_seconds:.6f}s "
            f"set={row.set_seconds:.6f}s"
        )
    print("Note: these are local observations, not universal guarantees.")


if __name__ == "__main__":
    main()

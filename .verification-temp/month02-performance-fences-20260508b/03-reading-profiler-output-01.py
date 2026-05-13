from __future__ import annotations

import cProfile
import io
import pstats
from pstats import SortKey


def clean_label(label: str) -> str:
    return label.strip().lower().replace(" ", "-")


def build_labels(count: int) -> list[str]:
    if count <= 0:
        raise ValueError("count must be positive")
    raw = (" New ", "Waiting Customer", "Resolved", "Triaged")
    return [clean_label(raw[index % len(raw)]) for index in range(count)]


def count_labels(labels: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    return counts


def workload() -> dict[str, int]:
    labels = build_labels(4_000)
    return count_labels(labels)


def profile_workload() -> str:
    profiler = cProfile.Profile()
    profiler.enable()
    result = workload()
    profiler.disable()

    stream = io.StringIO()
    pstats.Stats(profiler, stream=stream).strip_dirs().sort_stats(SortKey.TIME).print_stats(8)
    interpretation = [
        f"Result keys: {sorted(result)}",
        "Reading tip: SortKey.TIME emphasizes time spent inside each function.",
        "Reading tip: SortKey.CUMULATIVE emphasizes functions plus the work they call.",
    ]
    return "\n".join(interpretation) + "\n\n" + stream.getvalue()


def main() -> None:
    print(profile_workload())


if __name__ == "__main__":
    main()
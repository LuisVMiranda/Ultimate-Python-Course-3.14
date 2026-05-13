from __future__ import annotations

import hashlib
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass


@dataclass(frozen=True)
class Measurement:
    label: str
    seconds: float
    items: int


def digest_record(record: str, rounds: int) -> str:
    if rounds < 1:
        raise ValueError("rounds must be positive")
    digest = record.encode("utf-8")
    for _ in range(rounds):
        digest = hashlib.sha256(digest).digest()
    return digest.hex()[:16]


def run_sequential(records: list[str], rounds: int) -> list[str]:
    return [digest_record(record, rounds) for record in records]


def run_threaded(records: list[str], rounds: int, workers: int) -> list[str]:
    if workers < 1:
        raise ValueError("workers must be at least 1")
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(lambda record: digest_record(record, rounds), records))


def measure(label: str, function, repeats: int = 3) -> list[Measurement]:
    if repeats < 1:
        raise ValueError("repeats must be positive")
    measurements: list[Measurement] = []
    for _ in range(repeats):
        start = time.perf_counter()
        result = function()
        elapsed = time.perf_counter() - start
        measurements.append(Measurement(label, elapsed, len(result)))
    return measurements


def summarize(measurements: list[Measurement]) -> str:
    durations = [measurement.seconds for measurement in measurements]
    return (
        f"{measurements[0].label}: "
        f"best={min(durations):.4f}s "
        f"median={statistics.median(durations):.4f}s "
        f"runs={len(durations)}"
    )


def main() -> None:
    records = [f"fictional-record-{index}" for index in range(80)]
    rounds = 2_000
    sequential = run_sequential(records, rounds)
    threaded = run_threaded(records, rounds, workers=4)
    if sequential != threaded:
        raise RuntimeError("threaded result did not match sequential result")

    sequential_measurements = measure("sequential", lambda: run_sequential(records, rounds))
    threaded_measurements = measure("threaded-4", lambda: run_threaded(records, rounds, workers=4))
    print(summarize(sequential_measurements))
    print(summarize(threaded_measurements))
    print("Interpret these numbers only for this machine, build, workload, and worker count.")


if __name__ == "__main__":
    main()
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import blake2b
from os import process_cpu_count
from time import perf_counter


def checksum_score(record_id: str) -> int:
    payload = record_id.encode("utf-8")
    for _ in range(1_000):
        payload = blake2b(payload, digest_size=16).digest()
    return sum(payload)


def run_with_chunks(record_ids: list[str], chunksize: int) -> tuple[int, float]:
    workers = min(4, process_cpu_count() or 1)
    started = perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as executor:
        scores = list(executor.map(checksum_score, record_ids, chunksize=chunksize))
    elapsed = perf_counter() - started
    return sum(scores), elapsed


def main() -> None:
    record_ids = [f"CASE-{number:04d}" for number in range(120)]
    for chunksize in (1, 5, 20):
        total, elapsed = run_with_chunks(record_ids, chunksize)
        print(f"chunksize={chunksize:<2} total={total} seconds={elapsed:.3f}")


if __name__ == "__main__":
    main()

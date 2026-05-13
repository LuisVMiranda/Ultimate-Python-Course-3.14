from __future__ import annotations

from collections.abc import Iterable, Iterator
from itertools import batched, islice


def iter_event_ids(prefix: str, count: int) -> Iterator[str]:
    if count < 0:
        raise ValueError("count must not be negative")
    cleaned_prefix = prefix.strip().upper()
    if not cleaned_prefix:
        raise ValueError("prefix must not be blank")
    for number in range(1, count + 1):
        yield f"{cleaned_prefix}-{number:04d}"


def preview_items(items: Iterable[str], limit: int) -> list[str]:
    if limit <= 0:
        raise ValueError("limit must be positive")
    return list(islice(items, limit))


def build_batch_labels(items: Iterable[str], batch_size: int) -> list[str]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    labels: list[str] = []
    for batch_number, batch in enumerate(batched(items, batch_size), start=1):
        labels.append(f"batch {batch_number}: {len(batch)} items")
    return labels


def main() -> None:
    print(preview_items(iter_event_ids("evt", 1000), limit=3))
    print(build_batch_labels(iter_event_ids("job", 7), batch_size=3))


if __name__ == "__main__":
    main()
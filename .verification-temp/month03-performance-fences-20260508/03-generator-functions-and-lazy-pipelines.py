from __future__ import annotations

from collections.abc import Iterable, Iterator


def normalize_status(status: str) -> str:
    cleaned = status.strip().lower()
    if cleaned not in {"open", "waiting", "resolved"}:
        raise ValueError(f"unsupported status: {status!r}")
    return cleaned


def iter_valid_events(rows: Iterable[dict[str, str]]) -> Iterator[dict[str, str]]:
    for row in rows:
        event_id = row.get("event_id", "").strip()
        status = normalize_status(row.get("status", ""))
        if not event_id:
            continue
        yield {"event_id": event_id, "status": status}


def iter_open_event_ids(events: Iterable[dict[str, str]]) -> Iterator[str]:
    for event in events:
        if event["status"] == "open":
            yield event["event_id"]


def first_open_ids(rows: Iterable[dict[str, str]], limit: int) -> list[str]:
    if limit <= 0:
        raise ValueError("limit must be positive")

    results: list[str] = []
    for event_id in iter_open_event_ids(iter_valid_events(rows)):
        results.append(event_id)
        if len(results) == limit:
            break
    return results


def main() -> None:
    rows = [
        {"event_id": "EVT-1", "status": "open"},
        {"event_id": "EVT-2", "status": "waiting"},
        {"event_id": "EVT-3", "status": "open"},
    ]
    print(first_open_ids(rows, limit=2))


if __name__ == "__main__":
    main()
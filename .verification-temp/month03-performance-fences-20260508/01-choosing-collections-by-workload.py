from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SupportEvent:
    event_id: str
    owner: str
    status: str


def normalize_label(value: str) -> str:
    cleaned = value.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError("labels must not be blank")
    return cleaned


def summarize_events(events: list[SupportEvent], known_owners: set[str]) -> dict[str, object]:
    if not events:
        raise ValueError("at least one event is required")

    normalized_owners = {normalize_label(owner) for owner in known_owners}
    status_counts: dict[str, int] = {}
    unknown_owner_ids: list[str] = []

    for event in events:
        owner = normalize_label(event.owner)
        status = normalize_label(event.status)
        status_counts[status] = status_counts.get(status, 0) + 1
        if owner not in normalized_owners:
            unknown_owner_ids.append(event.event_id)

    return {
        "event_count": len(events),
        "status_counts": status_counts,
        "unknown_owner_ids": unknown_owner_ids,
    }


def main() -> None:
    events = [
        SupportEvent("EVT-001", "Ari", "Open"),
        SupportEvent("EVT-002", "Bea", "Waiting"),
        SupportEvent("EVT-003", "Unknown User", "Open"),
    ]
    summary = summarize_events(events, {"ari", "bea"})
    print(summary)


if __name__ == "__main__":
    main()
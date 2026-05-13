from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SharedValue:
    name: str
    mutable: bool
    touched_by_threads: bool
    protected_by_lock: bool


def classify_shared_value(value: SharedValue) -> str:
    if not value.touched_by_threads:
        return "low: not shared across threads"
    if not value.mutable:
        return "low: immutable shared value"
    if value.protected_by_lock:
        return "medium: mutable but explicitly protected"
    return "high: mutable shared value without a lock"


def review_values(values: list[SharedValue]) -> dict[str, str]:
    return {value.name: classify_shared_value(value) for value in values}


def main() -> None:
    values = [
        SharedValue("settings", mutable=False, touched_by_threads=True, protected_by_lock=False),
        SharedValue("processed_count", mutable=True, touched_by_threads=True, protected_by_lock=True),
        SharedValue("seen_ids", mutable=True, touched_by_threads=True, protected_by_lock=False),
    ]
    for name, risk in review_values(values).items():
        print(f"{name}: {risk}")


if __name__ == "__main__":
    main()
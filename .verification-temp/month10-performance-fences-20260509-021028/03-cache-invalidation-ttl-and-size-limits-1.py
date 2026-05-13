from __future__ import annotations

from dataclasses import dataclass
from time import monotonic
from typing import Callable


@dataclass(frozen=True)
class CacheEntry:
    value: str
    expires_at: float


class TTLCache:
    def __init__(self, ttl_seconds: float, max_entries: int, clock: Callable[[], float] = monotonic) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        if max_entries <= 0:
            raise ValueError("max_entries must be positive")
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self.clock = clock
        self.entries: dict[str, CacheEntry] = {}

    def get(self, key: str) -> str | None:
        entry = self.entries.get(key)
        if entry is None:
            return None
        if entry.expires_at <= self.clock():
            del self.entries[key]
            return None
        return entry.value

    def set(self, key: str, value: str) -> None:
        if len(self.entries) >= self.max_entries and key not in self.entries:
            oldest_key = min(self.entries, key=lambda existing: self.entries[existing].expires_at)
            del self.entries[oldest_key]
        self.entries[key] = CacheEntry(value=value, expires_at=self.clock() + self.ttl_seconds)

    def invalidate(self, key: str) -> None:
        self.entries.pop(key, None)


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def main() -> None:
    clock = FakeClock()
    cache = TTLCache(ttl_seconds=5.0, max_entries=2, clock=clock)
    cache.set("SKU-100", "Desk lamp")
    print(cache.get("SKU-100"))
    clock.advance(6.0)
    print(cache.get("SKU-100"))


if __name__ == "__main__":
    main()

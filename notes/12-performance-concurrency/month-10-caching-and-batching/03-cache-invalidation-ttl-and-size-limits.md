# Cache Invalidation, TTLs, and Size Limits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain time-to-live, invalidation, and eviction.
- Build a small TTL cache with a fake clock for deterministic tests.
- Avoid unbounded memory growth in long-running programs.
- Describe why freshness rules belong in the design, not as an afterthought.

## 🧠 Layman Explanation

A time-to-live, often shortened to TTL, is an expiration date for a cached answer. Milk in a refrigerator can be useful before its date and unsafe after it. Cached data works the same way: it may be correct for a while, then become stale.

> Key mental model: every cached value needs a rule for when it stops being trusted.

## 🌍 Why This Matters

Production systems often cache catalog data, configuration, feature flags, authentication metadata, and calculated summaries. Each has a different freshness requirement. A product description might tolerate minutes of delay. A permission decision might need immediate invalidation. A fraud signal might be dangerous if reused after new evidence arrives.

| Policy | What It Means | Good Use |
|---|---|---|
| TTL | Reuse until a time limit expires. | Catalog or reference data. |
| Manual invalidation | Remove a key after a known change. | Updated settings or edited record. |
| Size limit | Keep only a bounded number of entries. | Long-running services. |
| No cache | Always fetch or compute fresh. | Secrets, permissions, live balances. |

## 📚 Concept Walkthrough

TTL caches need a clock. Real code can use `time.monotonic()` because it is designed for measuring elapsed time. Tests should not sleep if they can avoid it. A fake clock makes expiration behavior deterministic and fast.

Size limits are separate from TTLs. A cache can contain many unexpired entries and still consume too much memory. Beginner code should start with simple eviction rules and clear metrics before reaching for more complex cache libraries.

## 💻 Code Example: TTL Cache with a Fake Clock

```python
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
```

The fake clock avoids slow tests and makes the expiration behavior easy to explain.

## ⚠️ Common Mistakes

- Using wall-clock time for elapsed-time measurement when `time.monotonic()` is a better fit.
- Setting a TTL without knowing the business freshness requirement.
- Forgetting to invalidate a cache after a known update.
- Letting a cache grow forever in a process that runs all day.
- Using sleep-heavy tests that become slow or flaky.

## 💡 Reminder

Freshness rules are part of correctness. They should be reviewed as carefully as the function that fetches the data.

## 🧼 Clean-Code Lens

- Inject the clock so expiration can be tested without waiting.
- Keep TTL and size-limit validation near initialization.
- Use explicit invalidation for known updates.
- Delete expired entries when you notice them.
- Keep eviction behavior simple until metrics prove you need something more complex.

## 🧪 Practice Tasks

1. Add hit and miss counters to the TTL cache.
2. Add a `clear_expired()` method that removes all expired entries.
3. Write a test plan for size-limit eviction with three keys and `max_entries=2`.
4. Explain why permissions should usually avoid long TTLs.
5. Add a `contains_fresh(key)` helper without exposing the cached value.

## ✅ Knowledge Check

1. What does TTL mean?
2. Why is `time.monotonic()` useful for expiration logic?
3. Why should tests use a fake clock instead of sleeping?
4. How is invalidation different from eviction?
5. Why can an unbounded cache hurt a long-running service?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: time to live, elapsed time, deterministic tests, known update vs capacity, memory growth
  WATCH: TTL is not the same as permission safety
END

PRACTICE
BEGIN
  ADD: metrics, clear_expired, contains_fresh
  TEST: fake clock, max_entries, expired removal
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `time.monotonic()`](https://docs.python.org/3.14/library/time.html#time.monotonic)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: `typing`](https://docs.python.org/3.14/library/typing.html)
- [Wikipedia: Cache invalidation](https://en.wikipedia.org/wiki/Cache_invalidation)

## 🧭 Takeaways

- TTLs define how long a cached answer can be trusted.
- Invalidation removes known-wrong data; eviction controls capacity.
- Fake clocks make cache tests fast, deterministic, and readable.

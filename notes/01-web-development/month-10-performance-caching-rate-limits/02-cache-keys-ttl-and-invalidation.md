# Cache Keys, TTL, and Invalidation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain caching in plain language.
- Design cache keys for read-heavy endpoint data.
- Use a time-to-live value to limit stale data.
- Explain invalidation and cache stampede risk.
- Build a small thread-safe TTL cache for educational use.

## 🧠 Layman Explanation

A cache is like keeping the most requested forms at the front desk instead of walking to the archive room every time. It saves effort when many people ask for the same thing.

> Key mental model: a cache is a shortcut with a memory, and every shortcut needs rules for when it is no longer safe.

The hardest part is not storing the answer. The hard part is knowing which request the answer belongs to, how long it may be reused, and when it must be thrown away.

## 🌍 Why This Matters

Many web endpoints repeat expensive work: querying the same public records, rebuilding the same JSON, reading the same configuration, or rendering the same public page. Caching can make those endpoints much cheaper.

Caching can also create serious bugs. If a cache key ignores a filter, users may see the wrong data. If it ignores identity, one user's private data may leak to another user. If it never expires, stale prices, outdated permissions, or removed content may remain visible.

## 📚 Concept Walkthrough

| Cache Concept | Meaning | Professional Question |
|---|---|---|
| Cache key | The label used to store and retrieve a cached value. | Does it include every input that changes the response? |
| Cache hit | The answer was already stored and still valid. | Can the endpoint skip expensive work? |
| Cache miss | No usable answer was stored. | What work must run now? |
| TTL | Time to live; how long an entry may be reused. | How stale can this response safely be? |
| Invalidation | Removing cached data before or after it expires. | What update makes old data unsafe? |
| Stampede | Many requests rebuild the same missing value at once. | Do concurrent misses overload the service? |

In Python, `functools.lru_cache()` is useful for pure functions with hashable arguments. Web endpoint caches often need TTLs, privacy rules, and explicit invalidation, so you must design the boundary carefully.

## 💻 Code Example

This educational cache uses `time.monotonic()` for expiration and `threading.Lock` to keep the internal dictionary coherent when multiple threads access it.

```python
from dataclasses import dataclass
from threading import Lock
from time import monotonic
from typing import Callable, Generic, TypeVar


T = TypeVar("T")


@dataclass(frozen=True)
class CacheEntry(Generic[T]):
    value: T
    expires_at: float


class TtlCache(Generic[T]):
    def __init__(self, ttl_seconds: float, max_entries: int = 128) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        if max_entries <= 0:
            raise ValueError("max_entries must be positive")

        self._ttl_seconds = ttl_seconds
        self._max_entries = max_entries
        self._entries: dict[str, CacheEntry[T]] = {}
        self._lock = Lock()

    def get_or_set(self, key: str, factory: Callable[[], T]) -> T:
        now = monotonic()

        with self._lock:
            entry = self._entries.get(key)
            if entry is not None and entry.expires_at > now:
                return entry.value

        value = factory()
        expires_at = monotonic() + self._ttl_seconds

        with self._lock:
            if len(self._entries) >= self._max_entries:
                oldest_key = next(iter(self._entries))
                self._entries.pop(oldest_key)
            self._entries[key] = CacheEntry(value=value, expires_at=expires_at)

        return value

    def invalidate(self, prefix: str = "") -> None:
        with self._lock:
            keys_to_remove = [
                key for key in self._entries if key.startswith(prefix)
            ]
            for key in keys_to_remove:
                self._entries.pop(key)


def catalog_cache_key(category: str, page: int, page_size: int) -> str:
    normalized_category = category.strip().lower() or "all"
    return f"catalog:v1:category={normalized_category}:page={page}:size={page_size}"


def example() -> str:
    cache: TtlCache[str] = TtlCache(ttl_seconds=30, max_entries=50)
    key = catalog_cache_key(category="Office", page=1, page_size=20)
    return cache.get_or_set(key, lambda: "expensive catalog JSON")


if __name__ == "__main__":
    print(example())
```

This cache is intentionally small. It demonstrates the design questions, not a complete replacement for a production cache service.

## ⚠️ Common Mistakes

- Using one key like `"catalog"` for responses that change by page, filter, user, language, or permission.
- Caching private data with a public key.
- Letting cache entries live forever because they made local tests faster.
- Forgetting to invalidate after a write that changes the cached read.
- Assuming a thread-safe dictionary lookup makes the entire cache policy race-free.

## 💡 Reminder

The safest cache key is boring: include every input that can change the answer.

## 🧼 Clean-Code Lens

- Put cache-key creation in one named function.
- Keep TTL values explicit and easy to review.
- Treat invalidation as part of the write path, not an optional cleanup.
- Avoid caching functions with side effects.
- Document what stale behavior is acceptable.

## 🧪 Practice Tasks

1. Add `language` to the catalog cache key.
2. Explain why `user_id` must be included if the endpoint returns private user-specific data.
3. Add a method that returns the current number of cache entries.
4. Write an invalidation prefix for all catalog pages in one category.
5. Describe a cache stampede in the catalog endpoint scenario.

## ✅ Knowledge Check

1. What is a cache key?
2. Why does TTL matter?
3. What can go wrong if a cache key ignores filters?
4. Why is private data dangerous to cache with a public key?
5. What does invalidation do?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: category, page, size, language, identity, version prefix
  WATCH: stale entries, private data, concurrent rebuilds
END

KNOWLEDGE CHECK
BEGIN
  USE: lookup label, expiration, wrong response, privacy leak, remove old value
END
```

## 🔗 Resources

- [Official Python `functools` documentation](https://docs.python.org/3.14/library/functools.html)
- [Official Python `time.monotonic()` documentation](https://docs.python.org/3.14/library/time.html#time.monotonic)
- [Official Python `threading.Lock` documentation](https://docs.python.org/3.14/library/threading.html#lock-objects)

## 🧭 Takeaways

- Caching improves repeated reads only when the reuse is correct.
- Cache keys must represent all response-changing inputs.
- TTL and invalidation control stale data risk.
- Concurrent cache access needs explicit design, not wishful thinking.

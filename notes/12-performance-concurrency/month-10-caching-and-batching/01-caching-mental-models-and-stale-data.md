# Caching Mental Models and Stale Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain caching in everyday language.
- Distinguish cache hits, misses, stale data, invalidation, and eviction.
- Decide when caching is unsafe because the answer changes too often.
- Build a tiny local cache that reports honest hit and miss metrics.

## 🧠 Layman Explanation

A cache is like keeping a frequently used note on your desk instead of walking to the filing cabinet every time. It saves time only when the note is still correct. If the filing cabinet changes and your desk note does not, the cache becomes a fast way to be wrong.

> Key mental model: caching trades freshness and memory for fewer repeated calculations or requests.

## 🌍 Why This Matters

Caching appears in web apps, API clients, data pipelines, desktop apps, games, and automation scripts. It can reduce latency, cost, and server load. It can also create correctness bugs when learners cache user-specific data, secret-bearing URLs, mutable objects, or answers that depend on the current time.

| Term | Plain Meaning | Professional Question |
|---|---|---|
| Cache hit | The answer was already stored. | Was the stored answer still valid? |
| Cache miss | The answer had to be computed or fetched. | Should this new answer be stored? |
| Stale data | Stored data is old enough to be misleading. | How will we refresh it? |
| Invalidation | Removing a cached value on purpose. | What event proves the value is no longer valid? |
| Eviction | Removing cached values to stay within limits. | Which old values should leave first? |

## 📚 Concept Walkthrough

Good caching starts with policy, not code. A professional cache design answers these questions:

- What exact input identifies the answer?
- How long is the answer allowed to be reused?
- Who is allowed to see the cached answer?
- How much memory or disk space can the cache use?
- What metric will prove the cache is helping?

Avoid caching when the function has side effects, returns fresh mutable objects, depends on randomness or current time, or includes private data in a way that could be reused across users.

## 💻 Code Example: Tiny Metrics-Aware Cache

```python
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ProductCache:
    values: dict[str, str] = field(default_factory=dict)
    hits: int = 0
    misses: int = 0

    def get(self, product_id: str, loader: callable) -> str:
        if product_id in self.values:
            self.hits += 1
            return self.values[product_id]

        self.misses += 1
        value = loader(product_id)
        self.values[product_id] = value
        return value

    def summary(self) -> dict[str, int]:
        return {
            "entries": len(self.values),
            "hits": self.hits,
            "misses": self.misses,
        }


def fake_product_loader(product_id: str) -> str:
    catalog = {
        "SKU-100": "Desk lamp",
        "SKU-200": "Keyboard",
    }
    if product_id not in catalog:
        raise KeyError(f"unknown product: {product_id}")
    return catalog[product_id]


def main() -> None:
    cache = ProductCache()
    for product_id in ["SKU-100", "SKU-200", "SKU-100"]:
        print(cache.get(product_id, fake_product_loader))
    print(cache.summary())


if __name__ == "__main__":
    main()
```

This example is intentionally simple. It teaches the vocabulary before adding expiration, size limits, batching, or thread-safety concerns.

## ⚠️ Common Mistakes

- Caching every function because it feels faster.
- Measuring only the happy path and ignoring stale data.
- Reusing a cache entry across users, accounts, tenants, or permission levels.
- Caching mutable return values and then modifying them elsewhere.
- Reporting speed gains without tracking hits, misses, and total work avoided.

## 💡 Reminder

A cache is useful only when it returns the right answer often enough to justify its risk and memory cost.

## 🧼 Clean-Code Lens

- Keep loading logic separate from cache lookup logic.
- Track hit and miss counts from the beginning.
- Use clear key names such as `product_id`, not vague names such as `x`.
- Avoid storing secrets, access tokens, or full private request URLs in cache keys.
- Treat unknown product IDs as explicit errors instead of silently caching `None`.

## 🧪 Practice Tasks

1. Add a `clear()` method that resets entries and metrics.
2. Add validation that rejects blank product IDs.
3. Add a `hit_rate()` method that returns `0.0` when no lookups have happened.
4. Explain one example where this cache would be unsafe in a real service.
5. Replace the product names with fictional support-plan names and keep the same cache behavior.

## ✅ Knowledge Check

1. What is the difference between a cache hit and a cache miss?
2. Why can stale data be worse than a slow request?
3. Why should a cache key avoid private tokens or user secrets?
4. Why is caching mutable output risky?
5. Which metric helps prove the cache is actually being used?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: hit, miss, stale, private key data, mutable aliasing, hit rate
  WATCH: fast wrong answer is still wrong
END

PRACTICE
BEGIN
  ADD: clear, validation, zero-safe hit_rate
  CONSIDER: user-specific data, permissions, freshness
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `functools`](https://docs.python.org/3.14/library/functools.html)
- [Official Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Wikipedia: Cache replacement policies](https://en.wikipedia.org/wiki/Cache_replacement_policies)

## 🧭 Takeaways

- Caching is a correctness decision before it is a performance decision.
- Hits and misses tell you whether the cache is being used.
- Stale data, private cache keys, and mutable values are common professional failure modes.

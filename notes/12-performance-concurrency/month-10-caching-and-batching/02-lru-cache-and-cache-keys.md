# `lru_cache()` and Cache Keys

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `functools.lru_cache()` for pure, repeatable functions.
- Explain why cached function arguments must be hashable.
- Design stable cache keys for local lookup work.
- Inspect cache statistics with `cache_info()`.

## 🧠 Layman Explanation

`lru_cache()` is like a small desk tray that keeps the most recently useful notes. When the tray fills up, the least recently used note is removed. This is helpful when recent requests are likely to repeat.

> Key mental model: an LRU cache remembers recent answers for the same hashable inputs.

## 🌍 Why This Matters

Professional Python code often has repeated calculations: formatting reference data, loading small local lookup tables, normalizing IDs, or scoring repeated rules. `lru_cache()` is useful for this kind of repeatable work because it is built into the standard library and exposes metrics.

It is not a universal API cache. A function wrapped by `lru_cache()` should be close to pure: the same input should mean the same answer for a useful period of time, and the function should not depend on hidden external state.

| Decision | Good Fit | Poor Fit |
|---|---|---|
| Input shape | Strings, numbers, tuples | Lists, dictionaries, mutable objects |
| Output | Immutable or treated as read-only | Fresh mutable object expected every call |
| Behavior | Same input gives same answer | Depends on time, random values, permissions |
| Side effects | None | Sends email, writes files, changes database |

## 📚 Concept Walkthrough

The cache key for `lru_cache()` is based on the function arguments. That means `lookup("sku-100")` and `lookup("SKU-100")` are different unless you normalize before calling the cached function. It also means user-specific or permission-specific inputs must be part of the key when they affect the answer.

Good cache key habits:

- Normalize identifiers before caching.
- Use tuples instead of lists for grouped inputs.
- Include tenant, locale, or permission level when those change the answer.
- Exclude secrets and raw tokens; use a safe public identifier instead.
- Keep key construction in one function so it can be reviewed.

## 💻 Code Example: Cached Local Price Label

```python
from __future__ import annotations

from functools import lru_cache


def normalize_sku(raw_sku: str) -> str:
    cleaned = raw_sku.strip().upper()
    if not cleaned.startswith("SKU-"):
        raise ValueError("SKU must start with 'SKU-'")
    return cleaned


@lru_cache(maxsize=4)
def build_price_label(normalized_sku: str, cents: int, currency: str) -> str:
    if cents < 0:
        raise ValueError("price cannot be negative")
    dollars, remainder = divmod(cents, 100)
    return f"{normalized_sku}: {currency.upper()} {dollars}.{remainder:02d}"


def label_for_display(raw_sku: str, cents: int, currency: str = "usd") -> str:
    normalized_sku = normalize_sku(raw_sku)
    return build_price_label(normalized_sku, cents, currency.lower())


def main() -> None:
    print(label_for_display(" sku-100 ", 1299))
    print(label_for_display("SKU-100", 1299))
    print(label_for_display("SKU-200", 2499))
    print(build_price_label.cache_info())


if __name__ == "__main__":
    main()
```

The wrapper `label_for_display()` normalizes input before the cached function runs. That prevents accidental duplicate keys for the same logical product.

## ⚠️ Common Mistakes

- Passing lists or dictionaries into a cached function and getting hashability errors.
- Forgetting that keyword argument order can affect distinct cache entries.
- Caching results that depend on the current user's permissions without including a permission-safe key.
- Setting `maxsize=None` in a long-running process without a memory plan.
- Treating `cache_info()` as a benchmark instead of a cache-use signal.

## 💡 Reminder

Cache keys are part of your data model. If the key is wrong, the cache can return the wrong answer perfectly quickly.

## 🧼 Clean-Code Lens

- Normalize inputs before they reach the cached function.
- Keep cached functions small and side-effect free.
- Bound `maxsize` unless you have a strong reason not to.
- Use `cache_clear()` when tests or lifecycle events require a fresh cache.
- Document whether the cached function is safe across users or tenants.

## 🧪 Practice Tasks

1. Add a `locale` argument and include it safely in the cached function.
2. Change the cache size to `2`, run more SKUs, and inspect `cache_info()`.
3. Add a test idea that proves lowercase and uppercase SKUs share one cache entry.
4. Explain why caching a function that reads today's exchange rate would be risky.
5. Add a `cache_clear()` call before a demonstration run and explain why tests often need that.

## ✅ Knowledge Check

1. Why must `lru_cache()` arguments be hashable?
2. What does LRU mean?
3. Why should raw secrets not appear in cache keys?
4. What does `cache_info()` help you observe?
5. Why should input normalization happen before caching?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: hashable, least recently used, safe identifiers, hits misses currsize, normalize before key
  WATCH: cache_info is not full performance proof
END

PRACTICE
BEGIN
  ADD: locale, maxsize experiment, cache_clear
  VERIFY: same logical SKU uses same normalized key
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `functools.lru_cache()`](https://docs.python.org/3.14/library/functools.html#functools.lru_cache)
- [Official Python 3.14 documentation: hashable glossary entry](https://docs.python.org/3.14/glossary.html#term-hashable)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python Wiki: Time Complexity](https://wiki.python.org/moin/TimeComplexity)

## 🧭 Takeaways

- `lru_cache()` is best for pure, repeatable, hashable-input functions.
- Cache key design protects correctness and privacy.
- Bounded caches are safer defaults for long-running programs.

# 05 - Caching, Batching, and Scalable Transformations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain caching and batching in practical terms.
- Use `functools.lru_cache()` only when inputs are stable and safe to remember.
- Use bounded batches to process large streams without loading everything.
- Design transformation code that separates parsing, normalization, aggregation, and output.
- Discuss tradeoffs between speed, memory, privacy, and simplicity.

## 🧠 Layman Explanation

Caching is remembering an answer so you do not redo the same work. If a store clerk looks up the same product code 500 times, it may help to keep that result nearby. Batching is handling work in sensible groups instead of one tiny piece at a time or everything at once.

Both ideas can help performance, but both can hurt design when used carelessly. A cache can grow too large or remember sensitive information. A batch can be so large that it defeats the purpose of streaming.

> Mental model: cache repeated stable answers; batch work in chunks small enough to control.

## 🌍 Why This Matters

Real transformation tools often repeat expensive cleanup:

- Normalizing the same product category many times.
- Looking up the same region code.
- Writing output too often.
- Sending one database or API operation per row.
- Holding millions of rows because the code has no batching boundary.

Professional Python code keeps these optimizations explicit. It also explains the tradeoff, because faster code that leaks secrets or consumes unbounded memory is not production-ready.

## 📚 Concept Walkthrough

| Technique | Plain Meaning | Good Fit | Risk |
|---|---|---|---|
| Caching | Remember repeated results | Pure normalization, stable lookup tables | Stale data, memory growth, private values |
| Batching | Process groups of records | Bulk writes, grouped validation, reports | Batch too large, error recovery complexity |
| Aggregation | Combine many rows into summaries | Totals, counts, grouped metrics | Wrong grouping key, hidden duplicate rules |
| Pipeline | Separate steps in order | Parse, validate, transform, output | Too many tiny abstractions too early |

## 🧮 Cache Decision Table

| Question | If Yes | If No |
|---|---|---|
| Does the same input repeat often? | Cache may help | Cache likely adds noise |
| Is the function deterministic? | Cache is safer | Avoid caching |
| Is the input non-sensitive? | Cache is less risky | Do not cache secrets or private payloads |
| Is memory bounded? | Set `maxsize` | Risk grows with input variety |

## 💻 Code Example: Cached Normalization With Bounded Batches

This example turns raw sales rows into summary updates. Category normalization is cached because many rows reuse the same category strings, and the normalized result depends only on that string.

```python
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from itertools import batched


@dataclass(frozen=True, slots=True)
class RawSale:
    product: str
    category: str
    region: str
    quantity: int
    unit_price: Decimal


@dataclass(frozen=True, slots=True)
class SummaryUpdate:
    region: str
    category: str
    revenue: Decimal


@lru_cache(maxsize=2_048)
def normalize_category(raw_category: str) -> str:
    cleaned = " ".join(raw_category.strip().casefold().split())
    if not cleaned:
        raise ValueError("category is required")
    return cleaned


def transform_batch(rows: Iterable[RawSale]) -> list[SummaryUpdate]:
    revenue_by_key: defaultdict[tuple[str, str], Decimal]
    revenue_by_key = defaultdict(lambda: Decimal("0.00"))

    for row in rows:
        if row.quantity < 0 or row.unit_price < Decimal("0"):
            raise ValueError("quantity and unit_price must be non-negative")
        region = " ".join(row.region.strip().casefold().split())
        if not region:
            raise ValueError("region is required")
        category = normalize_category(row.category)
        revenue_by_key[(region, category)] += row.unit_price * row.quantity

    return [
        SummaryUpdate(region, category, revenue)
        for (region, category), revenue in sorted(revenue_by_key.items())
    ]


def transform_in_batches(
    rows: Iterable[RawSale],
    batch_size: int = 500,
) -> Iterator[SummaryUpdate]:
    if batch_size < 1:
        raise ValueError("batch_size must be at least 1")

    for batch in batched(rows, batch_size):
        yield from transform_batch(batch)
```

The batch size is explicit and validated. The cache has a maximum size. The transformation still raises errors instead of silently hiding bad records.

## 🧪 Correctness Check

```python
def test_transform_batch_groups_revenue_by_region_and_category() -> None:
    rows = [
        RawSale("Notebook", " Office ", "North", 2, Decimal("4.50")),
        RawSale("Pen", "office", " north ", 3, Decimal("1.00")),
        RawSale("Cable", "Electronics", "South", 1, Decimal("8.00")),
    ]

    result = transform_batch(rows)

    assert result == [
        SummaryUpdate("north", "office", Decimal("12.00")),
        SummaryUpdate("south", "electronics", Decimal("8.00")),
    ]
```

Notice that the test describes the behavior: grouping and normalization. It does not require the implementation to use `lru_cache()`. That keeps tests useful if the cache later changes.

## 🔐 Safety and Reliability Notes

Caching and batching need boundaries:

- Do not cache passwords, tokens, personal messages, or full customer records.
- Use a `maxsize` on `lru_cache()` unless the input space is very small.
- Clear or restart caches when reference data changes.
- Keep batch sizes configurable within safe limits.
- Decide whether one bad row rejects the whole batch or becomes a counted validation failure.
- Log counts and line numbers, not full sensitive payloads.

## ⚠️ Common Mistakes

- Adding a cache before measuring repeated work.
- Caching a function that depends on time, environment variables, files, or database state.
- Letting a cache grow without a maximum size.
- Making batches so large that memory use spikes.
- Aggregating by a display label instead of a stable key.
- Mixing parsing, validation, aggregation, and file output in one long function.

## 💡 Reminder

A cache is a promise: "for this input, this answer is still valid." Do not make that promise when the data can change behind your back.

## 🧼 Clean-Code Lens

- Cache pure, small, deterministic functions.
- Keep batch size named and validated.
- Separate batch transformation from file reading and writing.
- Use dataclasses to make row shape obvious.
- Keep aggregation keys stable and documented.
- Measure cache hit usefulness before celebrating.

## 🧪 Practice Tasks

1. Add a cached `normalize_region()` function with a bounded cache.
2. Write a transformation that groups inventory value by warehouse and category.
3. Process rows in batches of 100 using `itertools.batched()`.
4. Add a correctness test for repeated category names with different spacing.
5. Write a short note explaining when you would remove the cache.

## ✅ Knowledge Check

1. What makes a function safe to cache?
2. Why should `lru_cache()` usually have a `maxsize`?
3. What problem does batching solve?
4. Why can batching make error handling more complicated?
5. Why should tests avoid requiring a cache implementation detail?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: lru_cache, maxsize, strip, casefold, empty input
END

TASK 2
BEGIN
  CONSIDER: stable grouping key, Decimal, validation, summary record
END

TASK 3
BEGIN
  CONSIDER: itertools.batched, batch_size check, yield from
END

TASK 4
BEGIN
  CONSIDER: same category after normalization, expected grouped total
END

TASK 5
BEGIN
  CONSIDER: low repetition, stale data, memory pressure, privacy risk
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: deterministic, bounded memory, chunking, partial failure, behavior tests
END
```

## 🔗 Resources

- [Python 3.14 `functools.lru_cache()` documentation](https://docs.python.org/3.14/library/functools.html#functools.lru_cache)
- [Python 3.14 `itertools.batched()` documentation](https://docs.python.org/3.14/library/itertools.html#itertools.batched)
- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- Caching helps repeated stable work, not every slow-looking function.
- Batching controls memory and can improve expensive repeated output operations.
- Cache size, batch size, and grouping keys should be explicit.
- Privacy and stale-data risks matter in performance code.
- Good tests protect transformation behavior while internals change.

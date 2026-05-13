# Month 10: Caching and Batching

## 🎯 Month Goal

This month teaches you how to reduce repeated work without lying to yourself about correctness. You will learn when caching is useful, how cache keys and invalidation protect accuracy, how batching reduces overhead, how rate limits shape client design, and how to build a local optimized API client that is faster because it does less unnecessary work.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Cache mental models and keys | Explain hits, misses, stale data, and safe cache keys. |
| 2 | Invalidation and limits | Add TTLs, explicit invalidation, and bounded cache size. |
| 3 | Batching and coalescing | Combine small requests into predictable batches. |
| 4 | Optimized API client capstone | Build and test a local fake-API client with caching, batching, and metrics. |

## Lessons

1. `01-caching-mental-models-and-stale-data.md`
2. `02-lru-cache-and-cache-keys.md`
3. `03-cache-invalidation-ttl-and-size-limits.md`
4. `04-batching-and-request-coalescing.md`
5. `05-rate-limits-backoff-and-measurement.md`
6. `06-optimized-api-client-capstone.md`

## Capstone

Build an optimized API client around a local fake product-service fixture. The client batches product lookups, caches successful responses with a short TTL, records hit/miss and batch metrics, writes a privacy-safe JSON report under `generated/`, and includes deterministic tests.

## Quality Gates

- Learner can distinguish cache hits, misses, stale data, invalidation, and eviction.
- Learner can design cache keys that avoid leaking private data or mixing different users' data.
- Learner can use `functools.lru_cache()` where function-level memoization is appropriate and avoid it where mutable output, side effects, or freshness matter.
- Learner can batch requests without hiding partial failures.
- Learner can explain rate-limit, timeout, retry, and backoff tradeoffs without calling live services.
- Learner can measure cache and batching behavior with deterministic local tests before claiming performance improvements.

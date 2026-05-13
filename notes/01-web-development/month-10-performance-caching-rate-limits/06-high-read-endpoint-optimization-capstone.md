# High-Read Endpoint Optimization Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan an optimization pass for a high-read endpoint.
- Combine measurement, TTL caching, HTTP cache headers, and rate limits.
- Explain what remains educational versus production-ready.
- Test the capstone's correctness and safety contracts.
- Present performance work as portfolio evidence.

## 🧠 Layman Explanation

This capstone is a controlled tune-up, not a race-car rebuild. You start with a useful endpoint, measure it, remove repeated work safely, label responses correctly, and prevent one caller from overwhelming the service.

> Key mental model: a professional optimization pass proves faster behavior while protecting correctness, privacy, and availability.

The goal is not to create the cleverest cache. The goal is to show disciplined engineering around a real backend concern.

## 🌍 Why This Matters

Backend teams regularly optimize endpoints that many people read and few people update: product catalogs, help-center articles, status pages, public profiles, package metadata, feature flags, and dashboard summaries.

A strong portfolio project should show the before-and-after story: baseline cost, design decision, tests, limits, known tradeoffs, and production gaps. Employers care about that reasoning because performance changes can create expensive bugs when they are rushed.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility |
|---|---|
| `catalog/data.py` | Load or build public catalog records. |
| `catalog/serialization.py` | Convert records into stable public JSON. |
| `catalog/cache.py` | Store bounded TTL entries by safe cache key. |
| `catalog/rate_limits.py` | Limit repeated calls per client identifier. |
| `catalog/app.py` | Route requests and attach response headers. |
| `tests/` | Prove baseline behavior, cache reuse, expiration, `304`, and `429`. |
| `README.md` | Explain measurements, budgets, tradeoffs, and production gaps. |

For this course, "high-read" means enough repeated reads to justify careful caching and rate limits. It does not mean fake claims about internet-scale traffic.

## 💻 Code Example

This compact version shows the capstone shape in one file. A portfolio implementation should split it into modules.

```python
from dataclasses import dataclass
from hashlib import sha256
from http import HTTPStatus
from time import monotonic, perf_counter
import json


@dataclass(frozen=True)
class Request:
    client_id: str
    category: str
    headers: dict[str, str]


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    body: str
    headers: dict[str, str]


@dataclass(frozen=True)
class CacheEntry:
    body: str
    expires_at: float


class CatalogCache:
    def __init__(self, ttl_seconds: float) -> None:
        self._ttl_seconds = ttl_seconds
        self._entries: dict[str, CacheEntry] = {}

    def get(self, key: str) -> str | None:
        entry = self._entries.get(key)
        if entry is None or entry.expires_at <= monotonic():
            return None
        return entry.body

    def set(self, key: str, body: str) -> None:
        self._entries[key] = CacheEntry(
            body=body,
            expires_at=monotonic() + self._ttl_seconds,
        )


class PerClientLimiter:
    def __init__(self, limit: int, window_seconds: float) -> None:
        self._limit = limit
        self._window_seconds = window_seconds
        self._windows: dict[str, tuple[int, float]] = {}

    def allowed(self, client_id: str) -> bool:
        now = monotonic()
        count, started_at = self._windows.get(client_id, (0, now))
        if now - started_at >= self._window_seconds:
            count = 0
            started_at = now
        if count >= self._limit:
            return False
        self._windows[client_id] = (count + 1, started_at)
        return True


def cache_key(category: str) -> str:
    normalized = category.strip().lower() or "all"
    return f"catalog:v1:category={normalized}"


def make_etag(body: str) -> str:
    return '"' + sha256(body.encode("utf-8")).hexdigest()[:16] + '"'


def build_catalog_json(category: str) -> str:
    products = [
        {"sku": "A-100", "name": "Notebook", "category": "office"},
        {"sku": "B-200", "name": "Travel Mug", "category": "kitchen"},
        {"sku": "C-300", "name": "Desk Lamp", "category": "office"},
    ]
    normalized = category.strip().lower()
    visible = [
        product
        for product in products
        if not normalized or product["category"] == normalized
    ]
    return json.dumps({"data": visible}, sort_keys=True, separators=(",", ":"))


def catalog_endpoint(
    request: Request,
    cache: CatalogCache,
    limiter: PerClientLimiter,
) -> Response:
    if not limiter.allowed(request.client_id):
        return Response(
            status=HTTPStatus.TOO_MANY_REQUESTS,
            body=json.dumps({"error": {"code": "rate_limited"}}),
            headers={"Retry-After": "60", "Cache-Control": "no-store"},
        )

    key = cache_key(request.category)
    body = cache.get(key)
    cache_status = "HIT"

    if body is None:
        cache_status = "MISS"
        body = build_catalog_json(request.category)
        cache.set(key, body)

    etag = make_etag(body)
    headers = {
        "Content-Type": "application/json",
        "Cache-Control": "public, max-age=30",
        "ETag": etag,
        "X-Cache": cache_status,
    }

    if request.headers.get("If-None-Match") == etag:
        return Response(status=HTTPStatus.NOT_MODIFIED, body="", headers=headers)

    return Response(status=HTTPStatus.OK, body=body, headers=headers)


def measure_request(request: Request, cache: CatalogCache, limiter: PerClientLimiter) -> None:
    started = perf_counter()
    response = catalog_endpoint(request, cache, limiter)
    elapsed_ms = (perf_counter() - started) * 1_000
    print(response.status.value, response.headers.get("X-Cache"), f"{elapsed_ms:.2f} ms")


if __name__ == "__main__":
    shared_cache = CatalogCache(ttl_seconds=30)
    shared_limiter = PerClientLimiter(limit=10, window_seconds=60)
    demo_request = Request(client_id="demo-client", category="office", headers={})
    measure_request(demo_request, shared_cache, shared_limiter)
    measure_request(demo_request, shared_cache, shared_limiter)
```

The example omits locks to keep the one-file sketch short. A real multi-threaded server should protect shared mutable cache and limiter state or use shared infrastructure designed for concurrency.

## ⚠️ Common Mistakes

- Claiming success without a baseline measurement.
- Caching private or permission-sensitive responses as `public`.
- Letting the rate limiter count by raw API token and then logging that token.
- Forgetting to test cache expiration and `304 Not Modified`.
- Treating a local in-memory cache as a distributed production cache.
- Ignoring write paths that should invalidate cached reads.

## 💡 Reminder

The capstone is complete when it proves behavior, not when it merely prints faster numbers.

## 🧼 Clean-Code Lens

- Keep measurement, caching, serialization, and rate limiting in separate modules.
- Use stable cache-key helper functions.
- Return explicit cache headers from response builders.
- Keep limits configurable and documented.
- Write README notes explaining stale-data tolerance and production gaps.

## 🧪 Practice Tasks

1. Create the module structure from the walkthrough table.
2. Record a baseline measurement before adding the cache.
3. Add tests proving the second identical request uses cached work.
4. Add tests for `ETag`, matching `If-None-Match`, and `304 Not Modified`.
5. Add tests proving the limiter returns `429` after the allowed number of requests.
6. Write a README section explaining what would change with a framework, CDN, metrics tool, and shared cache.

## ✅ Knowledge Check

1. What should an optimization capstone prove besides speed?
2. Why should cache-key creation live in one helper?
3. Why does `Cache-Control: no-store` belong on the rate-limit error response?
4. What production problem remains when a cache is stored only in local memory?
5. Why should the README include known tradeoffs and production gaps?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: baseline, modules, cache hit, etag, 304, 429, README evidence
  WATCH: private data, raw token logging, distributed deployment, stale data
END

KNOWLEDGE CHECK
BEGIN
  USE: correctness and safety, central policy, avoid storing abuse response, process-local state, honest portfolio evidence
END
```

## 🔗 Resources

- [Official Python `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [MDN HTTP caching guide](https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching)

## 🧭 Takeaways

- Performance capstones need measurement, not claims.
- Caching must protect privacy and correctness.
- Rate limits protect availability but need fair identifiers.
- A professional optimization story includes tests, tradeoffs, and production limits.

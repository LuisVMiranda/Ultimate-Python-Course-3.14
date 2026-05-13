# Optimized API Client Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local fake API client with batching, TTL caching, and metrics.
- Keep cache keys privacy-safe and permission-aware.
- Write a JSON optimization report under `generated/`.
- Test cache hits, misses, batch counts, expiration, and path safety deterministically.

## 🧠 Layman Explanation

This capstone is a delivery route planner for data requests. Instead of driving to the service once for every product ID, the client removes duplicates, groups IDs into small batches, reuses fresh answers, and records what work it avoided.

> Key mental model: an optimized client is correct first, then faster because it avoids repeated work.

## 🌍 Why This Matters

Backend, automation, data, and desktop applications often depend on APIs. A professional client should avoid live-service waste, protect private identifiers, handle partial misses, and produce evidence before claiming improvement. This capstone uses a fake local product service so learners can practice safely without network calls, credentials, or real customer data.

| Design Area | Capstone Behavior | Professional Reason |
|---|---|---|
| Cache keys | Uses tenant and SKU, never secrets. | Avoids cross-tenant data mixing. |
| TTL | Expires cached entries with a fake clock in tests. | Keeps freshness testable. |
| Batching | Fetches missing unique IDs in bounded groups. | Reduces fake service calls. |
| Partial misses | Returns per-item errors. | Avoids hiding missing records. |
| Metrics | Tracks hits, misses, batches, and fetched IDs. | Supports honest performance claims. |
| Output safety | Writes only under `generated/month10-optimized-api-client/`. | Keeps artifacts contained. |

## 📚 Concept Walkthrough

The client follows a careful sequence:

1. Normalize and validate requested SKUs.
2. Check the TTL cache for each tenant-aware key.
3. Coalesce missing unique SKUs.
4. Fetch missing SKUs in bounded batches from a fake local service.
5. Cache successful values only.
6. Return one result for each original requested SKU.
7. Write a report that describes metrics, not private data.

No code in this capstone calls the network, runs shell commands, reads secrets, scans private folders, or claims production speedups.

## 💻 Code Example: Complete Capstone

Save this as `optimized_api_client.py`. Run the demo with `python optimized_api_client.py`. Run tests with `python optimized_api_client.py --test`.

```python
from __future__ import annotations

import argparse
import json
import unittest
from dataclasses import asdict, dataclass, field
from pathlib import Path
from time import monotonic
from typing import Callable


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    cents: int


@dataclass(frozen=True)
class ClientResult:
    sku: str
    product: Product | None
    error: str | None
    source: str


@dataclass
class ClientMetrics:
    cache_hits: int = 0
    cache_misses: int = 0
    batches_sent: int = 0
    ids_fetched: int = 0


@dataclass(frozen=True)
class CacheEntry:
    product: Product
    expires_at: float


class FakeClock:
    def __init__(self) -> None:
        self.now = 500.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TTLProductCache:
    def __init__(self, ttl_seconds: float, clock: Callable[[], float] = monotonic) -> None:
        if ttl_seconds <= 0:
            raise ValueError("ttl_seconds must be positive")
        self.ttl_seconds = ttl_seconds
        self.clock = clock
        self.entries: dict[tuple[str, str], CacheEntry] = {}

    def get(self, tenant_id: str, sku: str) -> Product | None:
        key = (tenant_id, sku)
        entry = self.entries.get(key)
        if entry is None:
            return None
        if entry.expires_at <= self.clock():
            del self.entries[key]
            return None
        return entry.product

    def set(self, tenant_id: str, product: Product) -> None:
        key = (tenant_id, product.sku)
        self.entries[key] = CacheEntry(product=product, expires_at=self.clock() + self.ttl_seconds)


class FakeProductApi:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []
        self.catalog = {
            "SKU-100": Product("SKU-100", "Desk lamp", 1299),
            "SKU-200": Product("SKU-200", "Keyboard", 2499),
            "SKU-300": Product("SKU-300", "Notebook stand", 3999),
            "SKU-400": Product("SKU-400", "USB microphone", 7499),
        }

    def fetch_products(self, skus: list[str]) -> dict[str, Product]:
        self.calls.append(list(skus))
        return {sku: self.catalog[sku] for sku in skus if sku in self.catalog}


def normalize_sku(raw_sku: str) -> str:
    sku = raw_sku.strip().upper()
    if not sku:
        raise ValueError("SKU cannot be blank")
    if not sku.startswith("SKU-"):
        raise ValueError("SKU must start with 'SKU-'")
    return sku


def unique_preserving_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    unique: list[str] = []
    for value in values:
        if value not in seen:
            seen.add(value)
            unique.append(value)
    return unique


def chunks(values: list[str], size: int) -> list[list[str]]:
    if size <= 0:
        raise ValueError("batch size must be positive")
    return [values[index:index + size] for index in range(0, len(values), size)]


@dataclass
class OptimizedProductClient:
    api: FakeProductApi
    cache: TTLProductCache
    batch_size: int
    metrics: ClientMetrics = field(default_factory=ClientMetrics)

    def get_products(self, tenant_id: str, requested_skus: list[str]) -> list[ClientResult]:
        if not tenant_id.strip():
            raise ValueError("tenant_id cannot be blank")

        normalized = [normalize_sku(sku) for sku in requested_skus]
        unique_skus = unique_preserving_order(normalized)
        products_by_sku: dict[str, Product] = {}
        missing_skus: list[str] = []

        for sku in unique_skus:
            cached = self.cache.get(tenant_id, sku)
            if cached is None:
                self.metrics.cache_misses += 1
                missing_skus.append(sku)
            else:
                self.metrics.cache_hits += 1
                products_by_sku[sku] = cached

        for batch in chunks(missing_skus, self.batch_size):
            self.metrics.batches_sent += 1
            self.metrics.ids_fetched += len(batch)
            fetched = self.api.fetch_products(batch)
            for product in fetched.values():
                self.cache.set(tenant_id, product)
                products_by_sku[product.sku] = product

        results: list[ClientResult] = []
        for sku in normalized:
            product = products_by_sku.get(sku)
            if product is None:
                results.append(ClientResult(sku, None, "not found", "miss"))
            else:
                source = "cache_or_batch"
                results.append(ClientResult(sku, product, None, source))
        return results


def report_payload(client: OptimizedProductClient, results: list[ClientResult]) -> dict[str, object]:
    return {
        "metrics": asdict(client.metrics),
        "result_count": len(results),
        "not_found_count": sum(1 for result in results if result.error),
        "cache_entries": len(client.cache.entries),
        "privacy_note": "Report uses fictional SKUs and tenant labels only; it does not include secrets.",
        "performance_note": "Metrics show avoided fake work; benchmark real workloads before claiming speedups.",
    }


def safe_generated_output(path: Path) -> Path:
    generated_root = Path("generated").resolve()
    resolved = path.resolve()
    if generated_root != resolved and generated_root not in resolved.parents:
        raise ValueError("output path must stay under generated/")
    return resolved


def write_report(path: Path, payload: dict[str, object]) -> None:
    output_path = safe_generated_output(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def run_demo(output: Path) -> Path:
    clock = FakeClock()
    client = OptimizedProductClient(FakeProductApi(), TTLProductCache(ttl_seconds=30.0, clock=clock), batch_size=2)
    first = client.get_products("tenant-training", ["sku-100", "SKU-200", "SKU-100", "SKU-999"])
    second = client.get_products("tenant-training", ["SKU-100", "SKU-300"])
    payload = report_payload(client, first + second)
    write_report(output, payload)
    return output


class CapstoneTests(unittest.TestCase):
    def test_repeated_sku_is_fetched_once_in_first_call(self) -> None:
        clock = FakeClock()
        api = FakeProductApi()
        client = OptimizedProductClient(api, TTLProductCache(30.0, clock), batch_size=10)
        results = client.get_products("tenant-a", ["SKU-100", "SKU-100", "SKU-200"])
        self.assertEqual(api.calls, [["SKU-100", "SKU-200"]])
        self.assertEqual(len(results), 3)

    def test_second_call_uses_cache_for_fresh_value(self) -> None:
        clock = FakeClock()
        api = FakeProductApi()
        client = OptimizedProductClient(api, TTLProductCache(30.0, clock), batch_size=2)
        client.get_products("tenant-a", ["SKU-100"])
        client.get_products("tenant-a", ["SKU-100"])
        self.assertEqual(len(api.calls), 1)
        self.assertEqual(client.metrics.cache_hits, 1)

    def test_expired_value_is_fetched_again(self) -> None:
        clock = FakeClock()
        api = FakeProductApi()
        client = OptimizedProductClient(api, TTLProductCache(5.0, clock), batch_size=2)
        client.get_products("tenant-a", ["SKU-100"])
        clock.advance(6.0)
        client.get_products("tenant-a", ["SKU-100"])
        self.assertEqual(len(api.calls), 2)

    def test_tenant_id_is_part_of_cache_boundary(self) -> None:
        clock = FakeClock()
        api = FakeProductApi()
        client = OptimizedProductClient(api, TTLProductCache(30.0, clock), batch_size=2)
        client.get_products("tenant-a", ["SKU-100"])
        client.get_products("tenant-b", ["SKU-100"])
        self.assertEqual(len(api.calls), 2)

    def test_batch_size_controls_number_of_fake_calls(self) -> None:
        clock = FakeClock()
        api = FakeProductApi()
        client = OptimizedProductClient(api, TTLProductCache(30.0, clock), batch_size=2)
        client.get_products("tenant-a", ["SKU-100", "SKU-200", "SKU-300"])
        self.assertEqual(api.calls, [["SKU-100", "SKU-200"], ["SKU-300"]])

    def test_missing_sku_returns_per_item_error(self) -> None:
        clock = FakeClock()
        client = OptimizedProductClient(FakeProductApi(), TTLProductCache(30.0, clock), batch_size=2)
        result = client.get_products("tenant-a", ["SKU-999"])[0]
        self.assertEqual(result.error, "not found")
        self.assertIsNone(result.product)

    def test_safe_generated_output_rejects_external_path(self) -> None:
        with self.assertRaises(ValueError):
            safe_generated_output(Path("../outside-report.json"))

    def test_run_demo_writes_report(self) -> None:
        output = Path("generated/month10-optimized-api-client/test-report.json")
        if output.exists():
            output.unlink()
        written = run_demo(output)
        payload = json.loads(written.read_text(encoding="utf-8"))
        self.assertIn("metrics", payload)
        self.assertGreaterEqual(payload["result_count"], 1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Demonstrate a local optimized fake API client.")
    parser.add_argument("--output", default="generated/month10-optimized-api-client/report.json")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["capstone-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return

    output = run_demo(Path(args.output))
    print(f"Wrote optimized API client report to {output}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Claiming the client is production-ready because the fake demo is faster.
- Caching missing records forever and hiding newly created products.
- Leaving tenant or permission scope out of the cache key.
- Logging real tokens, full private URLs, or request bodies in optimization reports.
- Retrying huge batches without splitting or reporting per-item failures.
- Forgetting that cache behavior needs tests, not just manual runs.

## 💡 Reminder

Optimization that breaks correctness is not optimization; it is a faster bug.

## 🧼 Clean-Code Lens

- Separate fake API access, cache storage, batching helpers, reporting, and tests.
- Use dataclasses for structured products, results, metrics, and cache entries.
- Keep generated output inside a known folder.
- Use fake clocks instead of sleeps.
- Keep metrics honest: hits, misses, batches, fetched IDs, and missing records.

## 🧪 Practice Tasks

1. Add a `cache_hit` source value so cached results are reported separately from freshly batched results.
2. Add a maximum cache-entry count and a deterministic eviction test.
3. Add a safe route label such as `product_lookup` to the report without including URLs.
4. Add a simulated `429` response path that returns a retry plan instead of sleeping.
5. Adapt the fake catalog to a fictional internal tool inventory while keeping the tenant-aware cache key.

## ✅ Knowledge Check

1. Why does the cache key include `tenant_id`?
2. Why does the capstone cache only successful product fetches?
3. What metrics prove batching reduced fake service calls?
4. Why does the report avoid real URLs and secrets?
5. Why does the demo use a fake clock?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: tenant boundary, avoid stale missing records, batches ids_fetched calls, privacy-safe report, deterministic TTL tests
  WATCH: fake metrics are evidence for behavior, not production speed claims
END

PRACTICE
BEGIN
  ADD: cache_hit source, max entries, route label, 429 retry plan
  ADAPT: fictional inventory, same tenant-aware key
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `functools`](https://docs.python.org/3.14/library/functools.html)
- [Official Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A professional API client reduces unnecessary work while keeping correctness visible.
- Cache keys must respect tenant, permission, and privacy boundaries.
- Batching needs per-item results, bounded groups, and metrics.
- Deterministic tests protect cache expiration and optimization behavior from guesswork.

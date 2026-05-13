# Batching and Request Coalescing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain batching and request coalescing in plain language.
- Combine repeated item lookups into fewer fake service calls.
- Preserve input order while removing duplicate work.
- Report partial failures instead of hiding them.

## 🧠 Layman Explanation

Batching is like taking one shopping list to the store instead of driving there once per item. Request coalescing goes one step further: if three people ask for the same item, you buy it once and share the result.

> Key mental model: batching reduces overhead, but the client must still explain which individual items succeeded or failed.

## 🌍 Why This Matters

Many APIs support bulk lookup endpoints because one request with 50 IDs is often cheaper than 50 individual requests. Databases, search indexes, message queues, and remote services all reward work that is grouped carefully. Bad batching, however, can create large slow requests, confusing errors, and privacy leaks when unrelated users' data is mixed.

| Technique | Purpose | Risk |
|---|---|---|
| Batching | Reduce per-request overhead. | Oversized requests can time out. |
| Coalescing | Remove duplicate in-flight or planned work. | Must map results back to every caller. |
| Chunking | Split big batches into safe sizes. | Too-small chunks lose efficiency. |
| Partial failure reporting | Keep success and failure visible. | Hidden failures corrupt downstream work. |

## 📚 Concept Walkthrough

A beginner-friendly batching design usually follows five steps:

1. Validate IDs.
2. Preserve the original request order.
3. Remove duplicates before calling the service.
4. Chunk the unique IDs into bounded groups.
5. Map each original ID back to either a value or an error.

This lesson uses a fake local service, not a live API. That keeps the exercise deterministic and avoids teaching learners to hammer real services while practicing.

## 💻 Code Example: Batched Product Lookup

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LookupResult:
    product_id: str
    name: str | None
    error: str | None


class FakeProductService:
    def __init__(self) -> None:
        self.calls = 0
        self.catalog = {
            "SKU-100": "Desk lamp",
            "SKU-200": "Keyboard",
            "SKU-300": "Notebook stand",
        }

    def fetch_many(self, product_ids: list[str]) -> dict[str, str]:
        self.calls += 1
        return {product_id: self.catalog[product_id] for product_id in product_ids if product_id in self.catalog}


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
        raise ValueError("chunk size must be positive")
    return [values[index:index + size] for index in range(0, len(values), size)]


def lookup_products(service: FakeProductService, requested_ids: list[str], batch_size: int) -> list[LookupResult]:
    unique_ids = unique_preserving_order([product_id.strip().upper() for product_id in requested_ids])
    fetched: dict[str, str] = {}
    for group in chunks(unique_ids, batch_size):
        fetched.update(service.fetch_many(group))

    results: list[LookupResult] = []
    for product_id in requested_ids:
        normalized = product_id.strip().upper()
        name = fetched.get(normalized)
        error = None if name is not None else "not found"
        results.append(LookupResult(product_id=normalized, name=name, error=error))
    return results


def main() -> None:
    service = FakeProductService()
    results = lookup_products(service, ["sku-100", "SKU-100", "SKU-999", "SKU-200"], batch_size=2)
    for result in results:
        print(result)
    print({"service_calls": service.calls})


if __name__ == "__main__":
    main()
```

The duplicate `SKU-100` is fetched once, but the result list still includes an answer for each original request position.

## ⚠️ Common Mistakes

- Returning results in service order instead of the caller's requested order.
- Dropping duplicate requests and forgetting to report them back.
- Treating a partially missing batch as a total success.
- Making batches so large that retries and timeouts become more expensive.
- Combining data from different users or permission scopes into one unsafe batch.

## 💡 Reminder

Batching should reduce overhead without making individual outcomes harder to understand.

## 🧼 Clean-Code Lens

- Keep chunking in a small helper with input validation.
- Normalize IDs once and use a consistent representation.
- Return structured result objects instead of mixed strings and `None`.
- Keep service-call counting visible during tests.
- Treat missing IDs as explicit per-item errors.

## 🧪 Practice Tasks

1. Add validation that rejects blank product IDs.
2. Add a `batch_size=1` run and compare service-call counts.
3. Add a result field named `from_duplicate_request` for repeated IDs.
4. Explain why mixing multiple customers' private IDs in one batch could be unsafe.
5. Add a test idea proving output order matches input order.

## ✅ Knowledge Check

1. How is batching different from caching?
2. What does request coalescing remove?
3. Why should the output order usually match the input order?
4. Why are partial failures important in batch results?
5. Why should batch size have a limit?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: grouped calls, duplicate work, caller order, per-item error, timeout and retry cost
  WATCH: batching does not guarantee freshness
END

PRACTICE
BEGIN
  ADD: blank validation, duplicate flag, order test
  CONSIDER: customer boundary, permission scope
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: `itertools`](https://docs.python.org/3.14/library/itertools.html)
- [Official Python 3.14 documentation: `urllib.request`](https://docs.python.org/3.14/library/urllib.request.html)
- [Microsoft REST API Guidelines: Collections and batch operations](https://github.com/microsoft/api-guidelines)

## 🧭 Takeaways

- Batching reduces per-call overhead; coalescing removes duplicate planned work.
- Good batch clients preserve order and report per-item failures.
- Batch boundaries must respect privacy, permission, timeout, and retry limits.

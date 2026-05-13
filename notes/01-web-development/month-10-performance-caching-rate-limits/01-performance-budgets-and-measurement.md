# Performance Budgets and Measurement

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain web performance in plain language.
- Define a useful performance budget for a Python endpoint.
- Measure elapsed time with `time.perf_counter()`.
- Separate response-building cost from business-logic cost.
- Avoid common beginner optimization mistakes.

## 🧠 Layman Explanation

Performance is not "make everything fast somehow." It is closer to setting a delivery promise for a restaurant. If lunch should reach a table in ten minutes, the kitchen needs to know where time is going: waiting for ingredients, cooking, plating, or delivery.

> Key mental model: performance work starts by finding where time goes, not by guessing which code looks slow.

For a web endpoint, the promise might be "the product list should usually respond in under 100 milliseconds locally with 500 products." That promise is a performance budget. It gives you something concrete to measure and protect.

## 🌍 Why This Matters

Backend developers often work on endpoints that are called far more often than they are changed: product catalogs, public article lists, status pages, search suggestions, dashboards, and reporting summaries.

Without measurement, teams can waste time optimizing code that does not matter. Worse, they may introduce caching or concurrency that makes the system harder to reason about while the real bottleneck remains database access, serialization, template rendering, or repeated file reads.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Latency | How long one request takes. | "This endpoint responds in 42 ms locally." |
| Throughput | How many requests can be handled in a period. | "This process handles 300 requests per minute." |
| Performance budget | A target limit for acceptable cost. | "Catalog JSON must stay under 75 ms for 1,000 items." |
| Hot path | Code that runs frequently or under heavy traffic. | Product list serialization, auth checks, cache lookups. |
| Baseline | Current measured behavior before changes. | Proof that an optimization helped. |

The first professional habit is to make the hidden cost visible.

## 💻 Code Example

This example measures a read-heavy catalog endpoint without starting a server. It keeps request handling separate from measurement so the same handler can be tested normally.

```python
from dataclasses import dataclass
from http import HTTPStatus
import json
from time import perf_counter


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price_cents: int
    is_public: bool


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    body: str
    headers: dict[str, str]


def public_products(products: list[Product]) -> list[dict[str, object]]:
    visible: list[dict[str, object]] = []

    for product in products:
        if product.is_public:
            visible.append(
                {
                    "sku": product.sku,
                    "name": product.name,
                    "price_cents": product.price_cents,
                }
            )

    return visible


def catalog_endpoint(products: list[Product]) -> Response:
    payload = {"data": public_products(products)}
    body = json.dumps(payload, separators=(",", ":"))

    return Response(
        status=HTTPStatus.OK,
        body=body,
        headers={"Content-Type": "application/json"},
    )


def measure_endpoint(products: list[Product]) -> tuple[Response, float]:
    started = perf_counter()
    response = catalog_endpoint(products)
    elapsed_ms = (perf_counter() - started) * 1_000
    return response, elapsed_ms


def build_sample_catalog(size: int) -> list[Product]:
    return [
        Product(
            sku=f"SKU-{number:05d}",
            name=f"Desk Organizer {number}",
            price_cents=1500 + number,
            is_public=number % 7 != 0,
        )
        for number in range(size)
    ]


if __name__ == "__main__":
    response, elapsed_ms = measure_endpoint(build_sample_catalog(1_000))
    print(response.status.value, len(response.body), f"{elapsed_ms:.2f} ms")
```

This measurement is not a production benchmark. It is a local baseline that helps learners compare one version of the endpoint against another.

## ⚠️ Common Mistakes

- Optimizing before measuring the baseline.
- Measuring with `time.time()` instead of a monotonic performance timer.
- Timing print statements, debug logging, or setup work that is not part of the request.
- Treating one local run as proof of production behavior.
- Making the endpoint faster by removing validation, privacy filters, or error handling.

## 💡 Reminder

Fast but wrong is still wrong. A performance budget must protect correctness and safety, not replace them.

## 🧼 Clean-Code Lens

- Put expensive business logic in named functions that can be measured directly.
- Keep response objects small and predictable.
- Measure one behavior at a time.
- Record baseline input size when reporting timing.
- Prefer readability until measurement proves a section needs special treatment.

## 🧪 Practice Tasks

1. Add a performance budget: "1,000 products should serialize locally in under 50 ms."
2. Measure `public_products()` separately from `catalog_endpoint()`.
3. Add a `category` field and filter by category before serializing.
4. Write down which part of the endpoint is likely to become expensive first.
5. Explain why this local measurement is useful but not a production load test.

## ✅ Knowledge Check

1. What is a performance budget?
2. Why should you measure before adding a cache?
3. What does `time.perf_counter()` help you measure?
4. Why is one local run not enough to prove production performance?
5. What is dangerous about removing validation to make an endpoint faster?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: baseline size, elapsed milliseconds, handler boundary, filter cost
  WATCH: setup time, debug output, correctness shortcuts
END

KNOWLEDGE CHECK
BEGIN
  USE: target limit, evidence before change, monotonic elapsed time, environment difference, safe behavior
END
```

## 🔗 Resources

- [Official Python `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)

## 🧭 Takeaways

- Performance work begins with a measured baseline.
- A budget gives optimization a concrete goal.
- Endpoint code should stay testable while you measure it.
- Correctness, privacy, and error handling are part of the budget.

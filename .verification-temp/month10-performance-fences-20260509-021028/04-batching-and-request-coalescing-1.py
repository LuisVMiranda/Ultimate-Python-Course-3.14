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

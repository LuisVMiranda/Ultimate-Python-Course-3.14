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

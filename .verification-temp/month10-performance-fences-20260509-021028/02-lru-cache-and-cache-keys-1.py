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

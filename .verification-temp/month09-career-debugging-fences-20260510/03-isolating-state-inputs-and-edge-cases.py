from dataclasses import dataclass


@dataclass(frozen=True)
class CartItem:
    name: str
    quantity: int
    unit_price_cents: int


def cart_total_cents(items: list[CartItem], discount_cents: int = 0) -> int:
    subtotal = sum(item.quantity * item.unit_price_cents for item in items)
    total = subtotal - discount_cents
    if total < 0:
        return 0
    return total


def check_cart_cases() -> list[str]:
    cases = [
        ("one item", [CartItem("Notebook", 2, 500)], 0, 1000),
        ("empty cart", [], 0, 0),
        ("discount below subtotal", [CartItem("Pen", 1, 300)], 100, 200),
        ("discount above subtotal", [CartItem("Pen", 1, 300)], 500, 0),
    ]

    results: list[str] = []
    for label, items, discount, expected in cases:
        actual = cart_total_cents(items, discount)
        status = "PASS" if actual == expected else "FAIL"
        results.append(f"{label}: {status} expected={expected} actual={actual}")
    return results


if __name__ == "__main__":
    for result in check_cart_cases():
        print(result)

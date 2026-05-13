def apply_discount(price: float, percent: float) -> float:
    if price < 0:
        raise ValueError("price cannot be negative")
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return price * (1 - percent / 100)


def run_checks() -> None:
    assert apply_discount(100.0, 10.0) == 90.0
    assert apply_discount(80.0, 0.0) == 80.0
    assert apply_discount(80.0, 100.0) == 0.0
    assert round(apply_discount(19.99, 15.0), 2) == 16.99


if __name__ == "__main__":
    run_checks()
    print("All beginner assertion checks passed.")
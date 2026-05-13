from __future__ import annotations


def calculate_refund(amount_paid: float, cancellation_days: int) -> float:
    if amount_paid < 0:
        raise ValueError("amount_paid cannot be negative")
    if cancellation_days < 0:
        raise ValueError("cancellation_days cannot be negative")
    if cancellation_days >= 7:
        return round(amount_paid, 2)
    if cancellation_days >= 2:
        return round(amount_paid * 0.50, 2)
    return 0.0


def test_full_refund_window() -> None:
    assert calculate_refund(120.0, 8) == 120.0


def test_partial_refund_window() -> None:
    assert calculate_refund(120.0, 3) == 60.0


def test_no_refund_window() -> None:
    assert calculate_refund(120.0, 1) == 0.0

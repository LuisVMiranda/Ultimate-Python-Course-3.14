from __future__ import annotations

import unittest
from decimal import Decimal, ROUND_HALF_UP


CENTS = Decimal("0.01")


def money(value: str) -> Decimal:
    return Decimal(value).quantize(CENTS, rounding=ROUND_HALF_UP)


def calculate_fee(amount: Decimal, rate: Decimal) -> Decimal:
    if amount < Decimal("0.00"):
        raise ValueError("amount cannot be negative")
    if rate < Decimal("0.00"):
        raise ValueError("rate cannot be negative")
    return (amount * rate).quantize(CENTS, rounding=ROUND_HALF_UP)


def percentage_change(previous: Decimal, current: Decimal) -> Decimal:
    if previous == Decimal("0.00"):
        raise ValueError("previous value cannot be zero")
    return ((current - previous) / previous * Decimal("100")).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


class DecimalFinanceTests(unittest.TestCase):
    def test_fee_rounds_to_cents_with_half_up_rule(self) -> None:
        fee = calculate_fee(money("19.99"), Decimal("0.029"))

        self.assertEqual(fee, Decimal("0.58"))

    def test_percentage_change_uses_documented_two_decimal_places(self) -> None:
        change = percentage_change(money("80.00"), money("84.20"))

        self.assertEqual(change, Decimal("5.25"))

    def test_percentage_change_rejects_zero_baseline(self) -> None:
        with self.assertRaises(ValueError):
            percentage_change(Decimal("0.00"), money("10.00"))


if __name__ == "__main__":
    unittest.main()
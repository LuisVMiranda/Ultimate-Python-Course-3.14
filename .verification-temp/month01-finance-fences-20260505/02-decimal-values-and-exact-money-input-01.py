from __future__ import annotations

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import re
import unittest


CENTS = Decimal("0.01")
MONEY_TEXT = re.compile(r"^[0-9]+(?:\.[0-9]{1,2})?$")


def parse_money(text: str) -> Decimal:
    cleaned = text.strip()
    if not MONEY_TEXT.fullmatch(cleaned):
        raise ValueError("amount must be a non-negative decimal with at most two cents digits")
    try:
        return Decimal(cleaned).quantize(CENTS, rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise ValueError("amount is not a valid decimal") from exc


class MoneyParserTests(unittest.TestCase):
    def test_parse_whole_amount_as_cents(self) -> None:
        self.assertEqual(parse_money("42"), Decimal("42.00"))

    def test_parse_one_cent_digit(self) -> None:
        self.assertEqual(parse_money("42.5"), Decimal("42.50"))

    def test_reject_fractional_cents(self) -> None:
        with self.assertRaises(ValueError):
            parse_money("42.555")

    def test_reject_negative_amount(self) -> None:
        with self.assertRaises(ValueError):
            parse_money("-1.00")


if __name__ == "__main__":
    unittest.main()
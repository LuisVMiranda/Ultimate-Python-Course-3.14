from __future__ import annotations

import unittest
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from unittest.mock import Mock


@dataclass(frozen=True)
class Holding:
    symbol: str
    quantity: Decimal


@dataclass(frozen=True)
class HoldingValue:
    symbol: str
    market_value: Decimal
    as_of: date


def build_holding_values(
    holdings: list[Holding],
    as_of: date,
    quote_provider,
) -> list[HoldingValue]:
    values: list[HoldingValue] = []
    for holding in holdings:
        price = quote_provider(holding.symbol, as_of)
        values.append(
            HoldingValue(
                symbol=holding.symbol,
                market_value=(holding.quantity * price).quantize(Decimal("0.01")),
                as_of=as_of,
            )
        )
    return values


class DeterministicProviderTests(unittest.TestCase):
    def test_holding_values_use_injected_date_and_provider(self) -> None:
        provider = Mock(return_value=Decimal("12.50"))
        holdings = [Holding("FICT", Decimal("3"))]
        as_of = date(2026, 5, 5)

        values = build_holding_values(holdings, as_of, provider)

        self.assertEqual(values[0].market_value, Decimal("37.50"))
        self.assertEqual(values[0].as_of, as_of)
        provider.assert_called_once_with("FICT", as_of)

    def test_multiple_holdings_call_provider_for_each_symbol(self) -> None:
        prices = {"AAA": Decimal("2.00"), "BBB": Decimal("4.00")}

        def provider(symbol: str, as_of: date) -> Decimal:
            return prices[symbol]

        holdings = [Holding("AAA", Decimal("5")), Holding("BBB", Decimal("3"))]

        values = build_holding_values(holdings, date(2026, 5, 5), provider)

        self.assertEqual([value.market_value for value in values], [Decimal("10.00"), Decimal("12.00")])


if __name__ == "__main__":
    unittest.main()
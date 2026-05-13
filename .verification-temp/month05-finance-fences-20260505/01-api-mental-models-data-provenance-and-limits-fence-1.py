from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, UTC
from decimal import Decimal, InvalidOperation
import re
import unittest

SYMBOL_RE = re.compile(r"^[A-Z]{1,10}$")
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


@dataclass(frozen=True)
class MarketQuote:
    symbol: str
    price: Decimal
    currency: str
    as_of: datetime
    provider: str


def parse_utc_timestamp(raw: str) -> datetime:
    if not raw.endswith("Z"):
        raise ValueError("timestamp must end with Z for UTC")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo != UTC:
        raise ValueError("timestamp must be UTC")
    return parsed


def parse_quote(payload: dict[str, str]) -> MarketQuote:
    required = {"symbol", "price", "currency", "as_of", "provider"}
    missing = required.difference(payload)
    if missing:
        raise ValueError(f"missing fields: {', '.join(sorted(missing))}")

    symbol = payload["symbol"].strip().upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("symbol must be 1-10 uppercase letters")

    currency = payload["currency"].strip().upper()
    if not CURRENCY_RE.fullmatch(currency):
        raise ValueError("currency must use three uppercase letters")

    try:
        price = Decimal(payload["price"]).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("price must be decimal text") from exc
    if price <= Decimal("0.00"):
        raise ValueError("price must be greater than zero")

    provider = payload["provider"].strip()
    if not provider:
        raise ValueError("provider is required")

    return MarketQuote(
        symbol=symbol,
        price=price,
        currency=currency,
        as_of=parse_utc_timestamp(payload["as_of"]),
        provider=provider,
    )


class MarketQuoteParsingTests(unittest.TestCase):
    def test_valid_quote_preserves_provenance(self) -> None:
        quote = parse_quote(
            {
                "symbol": "pybk",
                "price": "101.235",
                "currency": "usd",
                "as_of": "2026-05-05T12:00:00Z",
                "provider": "Fictional Market Data Desk",
            }
        )

        self.assertEqual(quote.symbol, "PYBK")
        self.assertEqual(quote.price, Decimal("101.24"))
        self.assertEqual(quote.currency, "USD")
        self.assertEqual(quote.provider, "Fictional Market Data Desk")

    def test_invalid_symbol_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            parse_quote(
                {
                    "symbol": "PYBK!!",
                    "price": "101.23",
                    "currency": "USD",
                    "as_of": "2026-05-05T12:00:00Z",
                    "provider": "Fictional Market Data Desk",
                }
            )


if __name__ == "__main__":
    unittest.main()
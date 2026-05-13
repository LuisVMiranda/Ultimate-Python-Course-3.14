from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, UTC
from decimal import Decimal, InvalidOperation
import json
import re
import unittest

SYMBOL_RE = re.compile(r"^[A-Z]{1,10}$")
MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class MarketQuote:
    symbol: str
    price: Decimal
    currency: str
    as_of: datetime
    provider: str


def decode_json_object(raw: bytes, *, max_bytes: int = 50_000) -> dict[str, object]:
    if len(raw) > max_bytes:
        raise ValueError("response is too large for this educational fetcher")
    try:
        decoded = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("response must be valid UTF-8 JSON") from exc
    if not isinstance(decoded, dict):
        raise ValueError("response must be a JSON object")
    return decoded


def require_text(payload: dict[str, object], field: str) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be non-empty text")
    return value.strip()


def parse_price(raw: str) -> Decimal:
    if "," in raw or "$" in raw:
        raise ValueError("price must be plain decimal text")
    try:
        price = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("price must be decimal text") from exc
    if price <= Decimal("0.00"):
        raise ValueError("price must be positive")
    return price


def parse_as_of(raw: str) -> datetime:
    if not raw.endswith("Z"):
        raise ValueError("as_of must be an ISO 8601 UTC timestamp ending in Z")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo != UTC:
        raise ValueError("as_of must be UTC")
    return parsed


def parse_quote_payload(payload: dict[str, object]) -> MarketQuote:
    symbol = require_text(payload, "symbol").upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("symbol must be 1-10 uppercase letters")

    currency = require_text(payload, "currency").upper()
    if not re.fullmatch(r"^[A-Z]{3}$", currency):
        raise ValueError("currency must be three uppercase letters")

    return MarketQuote(
        symbol=symbol,
        price=parse_price(require_text(payload, "price")),
        currency=currency,
        as_of=parse_as_of(require_text(payload, "as_of")),
        provider=require_text(payload, "provider"),
    )


def parse_quote_response(raw: bytes) -> MarketQuote:
    return parse_quote_payload(decode_json_object(raw))


class JsonMarketDataValidationTests(unittest.TestCase):
    def test_parses_valid_quote_response(self) -> None:
        raw = json.dumps(
            {
                "symbol": "PYBK",
                "price": "100.105",
                "currency": "USD",
                "as_of": "2026-05-05T12:30:00Z",
                "provider": "Fictional Market Data Desk",
            }
        ).encode("utf-8")

        quote = parse_quote_response(raw)

        self.assertEqual(quote.price, Decimal("100.10"))
        self.assertEqual(quote.currency, "USD")

    def test_rejects_numeric_price_to_avoid_float_path(self) -> None:
        raw = json.dumps(
            {
                "symbol": "PYBK",
                "price": 100.10,
                "currency": "USD",
                "as_of": "2026-05-05T12:30:00Z",
                "provider": "Fictional Market Data Desk",
            }
        ).encode("utf-8")

        with self.assertRaises(ValueError):
            parse_quote_response(raw)


if __name__ == "__main__":
    unittest.main()
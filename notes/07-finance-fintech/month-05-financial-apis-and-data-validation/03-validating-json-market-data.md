# 03 - Validating JSON Market Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Decode JSON from bytes safely.
- Validate provider payload shape before calculation.
- Convert quote records into typed Python data.
- Report row-level validation errors without exposing unnecessary payload details.

## 🧠 Layman Explanation

JSON from an API is like a delivery box. The label may say "market quote," but you still open it carefully, check the contents, count the pieces, and reject anything unsafe before putting it on the shelf.

> Key mental model: decoding JSON is not validation; it only turns text into Python objects.

A professional finance script checks both the container and the contents.

## 🌍 Why This Matters

Provider responses can change. Fields can disappear, prices can arrive as numbers instead of strings, timestamps can be stale, and error pages can masquerade as JSON-like text. Validation protects later calculations and makes failures easier to diagnose.

| Validation Layer | Checks | Failure Example |
|---|---|---|
| Decode | Is it valid JSON? | Truncated response |
| Shape | Is the top level expected? | List when dict required |
| Required fields | Are all keys present? | Missing `as_of` |
| Type | Is each value the expected kind? | Numeric `price` instead of string |
| Domain | Does the value make financial sense? | Negative quote price |

## 📚 Concept Walkthrough

Keep validation explicit. A small validator is better than a large calculation function full of assumptions.

| Function | Responsibility |
|---|---|
| `decode_json_object` | Convert bytes into a dictionary |
| `require_text` | Check required string fields |
| `parse_price` | Convert decimal text into `Decimal` |
| `parse_quote_payload` | Build a `MarketQuote` only after validation |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Assuming `json.loads` validates domain rules | It only decodes syntax | Check schema and values separately |
| Accepting numeric JSON prices | May introduce float rounding | Require decimal text |
| Ignoring response size | Large input can waste memory | Set an educational byte limit |
| Returning raw payload errors | May expose provider/private data | Report field-level messages |
| Mixing validation with reporting | Harder to test failures | Build typed objects first |

## 💡 Reminder

Only validated objects should reach calculations or reports.

## 🧼 Clean-Code Lens

- Put JSON decoding in one function.
- Keep field checks small and named.
- Use `Decimal` conversion at the boundary.
- Reject values that do not match your documented schema.
- Write tests for both good payloads and bad payloads.

## 🧪 Practice Tasks

1. Add validation for a `market` field such as `NYSE` or `NASDAQ`.
2. Add a maximum symbol count if the provider returns multiple quotes.
3. Add a test for invalid UTF-8 bytes.
4. Add a test for an oversized response.
5. Return a list of validation issue strings instead of raising immediately.

## ✅ Knowledge Check

1. Why is decoding JSON different from validating market data?
2. Why does the example reject numeric JSON prices?
3. What does the response-size limit protect?
4. Why should validation errors avoid echoing raw payloads?
5. Which fields are needed for quote provenance?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: decode vs validate, Decimal text, bounded input
  WATCH: raw payload privacy, provider and timestamp provenance
END

PRACTICE
BEGIN
  ADD: market validation, count limit, invalid UTF-8 test
  OPTION: collect validation issues before report generation
END
```

## 🔗 Resources

- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

## 🧭 Takeaways

- JSON syntax success does not mean financial data is trustworthy.
- Money-like API values should enter your system as validated decimal text.
- Small validators make provider changes easier to diagnose.

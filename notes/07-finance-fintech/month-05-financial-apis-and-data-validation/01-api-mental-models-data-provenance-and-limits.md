# 01 - API Mental Models, Data Provenance, And Limits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a financial API in everyday language.
- Describe why market-data provenance matters.
- Identify fields that must be validated before use.
- Separate educational data reports from investment advice.

## 🧠 Layman Explanation

A financial API is like asking a trusted desk clerk for a current price sheet. The clerk may be reliable, late, incomplete, or using a different naming system than you expect. Your program should not treat the answer as true just because it arrived as JSON.

> Key mental model: remote financial data is borrowed evidence, not automatic truth.

In this month, every example uses fictional provider data. You will learn the engineering habits behind API work without calling live markets, handling real accounts, or pretending that a beginner script is regulated financial software.

## 🌍 Why This Matters

Finance teams use APIs for prices, rates, account events, filings, statements, and risk data. A professional script needs to preserve where data came from, when it was observed, what it means, and what it must not be used for.

| API Concern | Plain Meaning | Professional Habit |
|---|---|---|
| Provenance | Where the data came from | Keep provider and timestamp fields |
| Freshness | How old the data is | Compare timestamps before using cache |
| Schema | What fields are required | Validate before calculation |
| Precision | How values are represented | Use `Decimal` for money-like numbers |
| Limitations | What the data cannot prove | Add report notes and no-advice language |

## 📚 Concept Walkthrough

Before writing fetch code, decide what evidence your program needs.

| Field | Why It Matters | Example Rule |
|---|---|---|
| `symbol` | Identifies the instrument | Uppercase letters, bounded length |
| `price` | Main money-like value | Plain decimal text, positive |
| `currency` | Prevents mixed-money mistakes | Three uppercase letters |
| `as_of` | Says when the quote was observed | ISO 8601 UTC timestamp |
| `provider` | Keeps source traceability | Non-empty source name |

The first safety rule is simple: fetch later, validate first in your design.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Trusting every JSON field | Remote data can be missing or malformed | Validate required fields first |
| Dropping provider names | Reports lose traceability | Keep source metadata |
| Treating timestamps loosely | Stale data may look current | Parse explicit UTC timestamps |
| Using `float` for prices | Binary rounding can distort cents | Parse money-like text with `Decimal` |
| Giving advice from a quote | A quote is not a recommendation | Use no-advice report language |

## 💡 Reminder

If a field affects money, risk, or trust, validate it before your program uses it.

## 🧼 Clean-Code Lens

- Keep parsing separate from fetching.
- Use small validation functions for symbols, timestamps, and prices.
- Store provider and timestamp metadata with the value.
- Raise clear errors that help the caller fix the input.
- Do not log raw financial payloads unless you have a privacy reason and a minimization plan.

## 🧪 Practice Tasks

1. Add an `exchange` field and validate it with uppercase letters only.
2. Reject quotes older than a caller-provided cutoff timestamp.
3. Add a test for a missing `provider` field.
4. Write a report sentence that says the quote is educational and not advice.
5. Add a `source_url` field but keep it out of user-facing summaries.

## ✅ Knowledge Check

1. Why is remote market data not automatic truth?
2. Why should `provider` and `as_of` stay attached to a quote?
3. Why does the example parse price text with `Decimal`?
4. What makes a timestamp freshness check different from a price validation check?
5. Why should a beginner market-data report avoid advice language?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: provenance, freshness, schema validation, Decimal precision
  WATCH: remote data trust boundary, no-advice limitation
END

PRACTICE
BEGIN
  ADD: exchange validation, cutoff check, missing-provider test
  KEEP: source traceability, minimized report output
END
```

## 🔗 Resources

- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Official Python `re` documentation](https://docs.python.org/3.14/library/re.html)
- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

## 🧭 Takeaways

- API data is evidence that needs validation and context.
- Provenance and freshness are part of financial correctness.
- Educational finance scripts must be precise about limitations.

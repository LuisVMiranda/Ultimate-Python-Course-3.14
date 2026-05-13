from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import datetime, UTC, timedelta
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import shutil
from typing import Protocol
import unittest

SYMBOL_RE = re.compile(r"^[A-Z]{1,10}$")
MONEY_PLACES = Decimal("0.01")


class Provider(Protocol):
    def fetch_quote(self, symbol: str) -> dict[str, object]:
        ...


@dataclass(frozen=True)
class MarketQuote:
    symbol: str
    price: Decimal
    currency: str
    as_of: datetime
    provider: str


def validate_symbol(raw: str) -> str:
    symbol = raw.strip().upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("symbol must be 1-10 uppercase letters")
    return symbol


def parse_utc_timestamp(raw: str) -> datetime:
    if not raw.endswith("Z"):
        raise ValueError("timestamp must end with Z")
    parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if parsed.tzinfo != UTC:
        raise ValueError("timestamp must be UTC")
    return parsed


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


def parse_quote_payload(payload: dict[str, object]) -> MarketQuote:
    symbol = validate_symbol(require_text(payload, "symbol"))
    currency = require_text(payload, "currency").upper()
    if not re.fullmatch(r"^[A-Z]{3}$", currency):
        raise ValueError("currency must be three uppercase letters")
    return MarketQuote(
        symbol=symbol,
        price=parse_price(require_text(payload, "price")),
        currency=currency,
        as_of=parse_utc_timestamp(require_text(payload, "as_of")),
        provider=require_text(payload, "provider"),
    )


def quote_to_payload(quote: MarketQuote) -> dict[str, str]:
    return {
        "symbol": quote.symbol,
        "price": str(quote.price),
        "currency": quote.currency,
        "as_of": quote.as_of.isoformat().replace("+00:00", "Z"),
        "provider": quote.provider,
    }


def cache_path(cache_dir: Path, symbol: str) -> Path:
    return cache_dir / f"{validate_symbol(symbol)}.json"


def write_cache(cache_dir: Path, quote: MarketQuote, now: datetime) -> None:
    if now.tzinfo != UTC:
        raise ValueError("cache write time must be UTC")
    cache_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "stored_at": now.isoformat().replace("+00:00", "Z"),
        "payload": quote_to_payload(quote),
    }
    cache_path(cache_dir, quote.symbol).write_text(json.dumps(record, indent=2), encoding="utf-8")


def read_cache(cache_dir: Path, symbol: str, now: datetime, max_age: timedelta) -> MarketQuote:
    path = cache_path(cache_dir, symbol)
    if not path.exists():
        raise FileNotFoundError("no usable cache entry")
    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or not isinstance(record.get("payload"), dict):
        raise ValueError("cache record has invalid shape")
    stored_at = parse_utc_timestamp(require_text(record, "stored_at"))
    if now - stored_at > max_age:
        raise ValueError("cache entry is stale")
    quote = parse_quote_payload(record["payload"])
    if quote.symbol != validate_symbol(symbol):
        raise ValueError("cache symbol mismatch")
    return quote


def fetch_with_cache(
    provider: Provider,
    symbol: str,
    cache_dir: Path,
    now: datetime,
    max_age: timedelta,
) -> tuple[MarketQuote, str]:
    safe_symbol = validate_symbol(symbol)
    try:
        quote = parse_quote_payload(provider.fetch_quote(safe_symbol))
    except TimeoutError:
        return read_cache(cache_dir, safe_symbol, now, max_age), "cache"
    if quote.symbol != safe_symbol:
        raise ValueError("provider returned the wrong symbol")
    write_cache(cache_dir, quote, now)
    return quote, "fresh"


def money_text(value: Decimal) -> str:
    return str(value.quantize(MONEY_PLACES))


def build_report(quote: MarketQuote, source: str) -> dict[str, object]:
    return {
        "metadata": {
            "purpose": "educational fictional market data report",
            "source": source,
            "provider": quote.provider,
            "limitations": "quote observation only; not trading, investment, tax, banking, or financial advice",
        },
        "quote": {
            "symbol": quote.symbol,
            "price": money_text(quote.price),
            "currency": quote.currency,
            "as_of": quote.as_of.isoformat().replace("+00:00", "Z"),
        },
    }


class FixtureProvider:
    def __init__(self, fixture_path: Path) -> None:
        self.fixture_path = fixture_path

    def fetch_quote(self, symbol: str) -> dict[str, object]:
        payload = json.loads(self.fixture_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise ValueError("fixture payload must be an object")
        return payload


def write_market_report(
    provider: Provider,
    symbol: str,
    cache_dir: Path,
    output_path: Path,
    now: datetime,
    max_age: timedelta,
) -> dict[str, object]:
    quote, source = fetch_with_cache(provider, symbol, cache_dir, now, max_age)
    report = build_report(quote, source)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a fictional market data report.")
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--fixture", required=True, type=Path)
    parser.add_argument("--cache-dir", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = write_market_report(
        FixtureProvider(args.fixture),
        args.symbol,
        args.cache_dir,
        args.output,
        datetime.now(UTC),
        timedelta(minutes=15),
    )
    print(f"wrote {report['quote']['symbol']} report to {args.output}")
    return 0


class MarketDataFetcherCapstoneTests(unittest.TestCase):
    def test_writes_fresh_report_and_cache(self) -> None:
        workspace = Path(".verification-temp") / "market-fetcher-capstone-fresh"
        if workspace.exists():
            shutil.rmtree(workspace)
        workspace.mkdir(parents=True)
        fixture = workspace / "quote.json"
        output = workspace / "report.json"
        fixture.write_text(
            json.dumps(
                {
                    "symbol": "PYBK",
                    "price": "100.125",
                    "currency": "USD",
                    "as_of": "2026-05-05T12:00:00Z",
                    "provider": "Fictional Market Data Desk",
                }
            ),
            encoding="utf-8",
        )

        report = write_market_report(
            FixtureProvider(fixture),
            "PYBK",
            workspace / "cache",
            output,
            datetime(2026, 5, 5, 12, 1, tzinfo=UTC),
            timedelta(minutes=15),
        )

        self.assertEqual(report["metadata"]["source"], "fresh")
        self.assertEqual(report["quote"]["price"], "100.12")
        self.assertTrue((workspace / "cache" / "PYBK.json").exists())

    def test_timeout_uses_cache_with_source_label(self) -> None:
        workspace = Path(".verification-temp") / "market-fetcher-capstone-cache"
        if workspace.exists():
            shutil.rmtree(workspace)
        cache_dir = workspace / "cache"
        cached_quote = MarketQuote(
            symbol="PYBK",
            price=Decimal("99.99"),
            currency="USD",
            as_of=datetime(2026, 5, 5, 11, 59, tzinfo=UTC),
            provider="Fictional Market Data Desk",
        )
        now = datetime(2026, 5, 5, 12, 5, tzinfo=UTC)
        write_cache(cache_dir, cached_quote, now - timedelta(minutes=2))

        class TimeoutProvider:
            def fetch_quote(self, symbol: str) -> dict[str, object]:
                raise TimeoutError("temporary provider timeout")

        report = write_market_report(
            TimeoutProvider(),
            "PYBK",
            cache_dir,
            workspace / "report.json",
            now,
            timedelta(minutes=15),
        )

        self.assertEqual(report["metadata"]["source"], "cache")
        self.assertEqual(report["quote"]["price"], "99.99")

    def test_wrong_provider_symbol_fails(self) -> None:
        class WrongSymbolProvider:
            def fetch_quote(self, symbol: str) -> dict[str, object]:
                return {
                    "symbol": "OTHER",
                    "price": "100.00",
                    "currency": "USD",
                    "as_of": "2026-05-05T12:00:00Z",
                    "provider": "Fictional Market Data Desk",
                }

        with self.assertRaises(ValueError):
            fetch_with_cache(
                WrongSymbolProvider(),
                "PYBK",
                Path(".verification-temp") / "unused-cache",
                datetime(2026, 5, 5, 12, 0, tzinfo=UTC),
                timedelta(minutes=15),
            )


if __name__ == "__main__":
    unittest.main()
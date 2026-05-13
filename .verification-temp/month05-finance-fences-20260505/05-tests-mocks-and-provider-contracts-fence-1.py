from __future__ import annotations

import json
from typing import Protocol
from unittest.mock import Mock
import unittest


class ProviderClient(Protocol):
    def fetch_quote(self, symbol: str) -> bytes:
        ...


def decode_provider_quote(client: ProviderClient, symbol: str) -> dict[str, object]:
    if not symbol.isalpha() or len(symbol) > 10:
        raise ValueError("symbol must be 1-10 letters")
    raw = client.fetch_quote(symbol.upper())
    decoded = json.loads(raw.decode("utf-8"))
    if not isinstance(decoded, dict):
        raise ValueError("provider response must be an object")
    required = {"symbol", "price", "currency", "as_of", "provider"}
    missing = required.difference(decoded)
    if missing:
        raise ValueError(f"provider response missing: {', '.join(sorted(missing))}")
    return decoded


def provider_report(client: ProviderClient, symbol: str) -> dict[str, object]:
    quote = decode_provider_quote(client, symbol)
    return {
        "symbol": quote["symbol"],
        "price": quote["price"],
        "currency": quote["currency"],
        "source": quote["provider"],
        "limitations": "educational quote only; not trading or investment advice",
    }


class ProviderContractTests(unittest.TestCase):
    def test_provider_called_with_normalized_symbol(self) -> None:
        client = Mock()
        client.fetch_quote.return_value = json.dumps(
            {
                "symbol": "PYBK",
                "price": "100.00",
                "currency": "USD",
                "as_of": "2026-05-05T12:00:00Z",
                "provider": "Fictional Market Data Desk",
            }
        ).encode("utf-8")

        report = provider_report(client, "pybk")

        client.fetch_quote.assert_called_once_with("PYBK")
        self.assertEqual(report["source"], "Fictional Market Data Desk")
        self.assertIn("not trading", report["limitations"])

    def test_missing_field_breaks_contract(self) -> None:
        client = Mock()
        client.fetch_quote.return_value = b'{"symbol": "PYBK", "price": "100.00"}'

        with self.assertRaises(ValueError):
            provider_report(client, "PYBK")

    def test_invalid_symbol_does_not_call_provider(self) -> None:
        client = Mock()

        with self.assertRaises(ValueError):
            provider_report(client, "PYBK!!")

        client.fetch_quote.assert_not_called()


if __name__ == "__main__":
    unittest.main()
from __future__ import annotations

from dataclasses import dataclass
import os
import re
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request
import unittest

SYMBOL_RE = re.compile(r"^[A-Z]{1,10}$")


class Fetcher(Protocol):
    def __call__(self, request: Request, timeout: int) -> bytes:
        ...


@dataclass(frozen=True)
class ApiSettings:
    base_url: str
    api_key: str
    user_agent: str = "PythonCourse-FictionalMarketFetcher/1.0"
    timeout_seconds: int = 10


def load_settings(env: dict[str, str] | None = None) -> ApiSettings:
    source = os.environ if env is None else env
    api_key = source.get("FICTIONAL_MARKET_API_KEY", "").strip()
    if not api_key:
        raise ValueError("FICTIONAL_MARKET_API_KEY is required")
    return ApiSettings(base_url="https://api.example.test", api_key=api_key)


def validate_symbol(raw: str) -> str:
    symbol = raw.strip().upper()
    if not SYMBOL_RE.fullmatch(symbol):
        raise ValueError("symbol must be 1-10 uppercase letters")
    return symbol


def build_quote_request(symbol: str, settings: ApiSettings) -> Request:
    safe_symbol = validate_symbol(symbol)
    url = f"{settings.base_url.rstrip('/')}/quotes/{safe_symbol}"
    return Request(
        url,
        headers={
            "User-Agent": settings.user_agent,
            "Authorization": f"Bearer {settings.api_key}",
            "Accept": "application/json",
        },
        method="GET",
    )


def fetch_quote_bytes(symbol: str, settings: ApiSettings, fetcher: Fetcher) -> bytes:
    request = build_quote_request(symbol, settings)
    try:
        return fetcher(request, settings.timeout_seconds)
    except HTTPError as exc:
        if exc.code == 429:
            raise RuntimeError("provider rate limit reached; retry later or use cache") from exc
        if 500 <= exc.code <= 599:
            raise RuntimeError("temporary provider failure") from exc
        raise ValueError(f"provider rejected request with status {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError("network boundary failed; retry later or use cache") from exc


class RequestBoundaryTests(unittest.TestCase):
    def test_build_request_keeps_secret_in_header_only(self) -> None:
        settings = ApiSettings(base_url="https://api.example.test", api_key="secret-key")
        request = build_quote_request("pybk", settings)

        self.assertEqual(request.full_url, "https://api.example.test/quotes/PYBK")
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.headers["Authorization"], "Bearer secret-key")
        self.assertNotIn("secret-key", request.full_url)

    def test_fetcher_receives_timeout(self) -> None:
        calls: list[tuple[str, int]] = []

        def fake_fetcher(request: Request, timeout: int) -> bytes:
            calls.append((request.full_url, timeout))
            return b'{"symbol": "PYBK"}'

        settings = ApiSettings(base_url="https://api.example.test", api_key="secret-key")
        payload = fetch_quote_bytes("PYBK", settings, fake_fetcher)

        self.assertEqual(payload, b'{"symbol": "PYBK"}')
        self.assertEqual(calls, [("https://api.example.test/quotes/PYBK", 10)])


if __name__ == "__main__":
    unittest.main()
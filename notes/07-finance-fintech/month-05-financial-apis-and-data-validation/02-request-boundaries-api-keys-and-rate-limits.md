# 02 - Request Boundaries, API Keys, And Rate Limits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a request object without exposing secrets.
- Explain timeouts, user agents, and rate limits in plain language.
- Inject a fetch function so tests avoid live network calls.
- Handle temporary API failures without hiding permanent validation errors.

## 🧠 Layman Explanation

Calling an API is like entering a professional office. You identify your app, ask for one specific thing, respect the office rules, and avoid shouting private credentials in the hallway.

> Key mental model: a request boundary is where your program must be polite, patient, and secret-safe.

This lesson still avoids live calls. The point is to design the boundary correctly before real credentials or real providers enter the picture.

## 🌍 Why This Matters

Financial data providers often require API keys, rate limits, user-agent headers, attribution, and careful error handling. A script that works once but leaks keys, retries too aggressively, or ignores provider errors is not job-ready.

| Boundary | Risk | Good Habit |
|---|---|---|
| API key | Secret leak | Read from environment, never print it |
| Timeout | Hanging process | Set a bounded timeout |
| User agent | Provider policy | Identify the educational app |
| Rate limit | Service abuse | Slow down and cache results |
| HTTP error | Wrong business decision | Separate temporary from permanent failures |

## 📚 Concept Walkthrough

A request plan should describe the call without making it yet.

| Request Part | Example | Reason |
|---|---|---|
| Base URL | `https://api.example.test/quotes/PYBK` | One clear endpoint |
| Headers | `User-Agent`, `Authorization` | Provider identification and auth |
| Timeout | `10` seconds | Prevents indefinite waits |
| Symbol | `PYBK` | Validated before URL construction |
| Fetch function | Injectable callable | Makes tests deterministic |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Putting API keys in URLs | URLs can appear in logs and history | Use headers and avoid printing them |
| No timeout | A script can hang indefinitely | Pass a bounded timeout |
| Retrying every error | Permanent errors become noisy | Classify status codes |
| Testing against live providers | Tests become flaky and costly | Inject fake fetchers |
| Ignoring rate limits | Violates provider expectations | Cache, slow down, and respect 429 responses |

## 💡 Reminder

Do not make a network call until the symbol, settings, timeout, and secret-handling story are clear.

## 🧼 Clean-Code Lens

- Keep environment loading separate from request construction.
- Validate symbols before building URLs.
- Pass a fetcher callable into business logic for testability.
- Convert provider/network exceptions into clear domain errors.
- Never include API keys in exception messages, URLs, reports, or test snapshots.

## 🧪 Practice Tasks

1. Add a `max_symbols_per_run` setting and validate it before fetching.
2. Add a fake `HTTPError` test for status `429`.
3. Add a `Retry-After` note to the rate-limit error message without exposing headers blindly.
4. Add an allowlist of supported currency codes.
5. Write a short README warning that real provider keys should stay outside Git.

## ✅ Knowledge Check

1. Why should API keys not appear in URLs?
2. Why does the example inject a fetcher function?
3. What does a timeout protect against?
4. Why is HTTP `429` different from a malformed symbol?
5. Why should live provider tests be avoided in a beginner portfolio project?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: secrets, logs, timeout, fake fetcher, rate limit
  WATCH: temporary vs permanent failure, deterministic tests
END

PRACTICE
BEGIN
  ADD: run limit, 429 test, retry-after note, currency allowlist
  PROTECT: keys outside source control and report output
END
```

## 🔗 Resources

- [Official Python `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Official Python `urllib.error` documentation](https://docs.python.org/3.14/library/urllib.error.html)
- [Official Python `os` documentation](https://docs.python.org/3.14/library/os.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [SEC EDGAR fair access guidance](https://www.sec.gov/os/accessing-edgar-data)

## 🧭 Takeaways

- Request code is a security and reliability boundary.
- API keys belong in secret-aware configuration, not URLs or logs.
- Mocked fetchers let you prove behavior without calling live providers.

# 05 - Tests, Mocks, And Provider Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain provider contracts in beginner-friendly terms.
- Use `unittest.mock` to test API boundary behavior.
- Test success, rate limit, timeout, and malformed payload cases.
- Keep financial API tests deterministic and secret-free.

## 🧠 Layman Explanation

A provider contract is the promise your code expects from an API: "When I ask for quote `PYBK`, I receive JSON with these fields and meanings." A mock is a rehearsal partner that follows or breaks that promise on command.

> Key mental model: mocks let you practice provider behavior without depending on the provider.

Good tests make your assumptions visible before money-like calculations depend on them.

## 🌍 Why This Matters

Live provider tests can fail because of network outages, rate limits, changed credentials, or market schedules. Professional teams usually keep fast unit tests local and deterministic, then run limited integration tests separately with controlled credentials.

| Test Type | Uses Live Network? | Purpose |
|---|---:|---|
| Unit test | No | Validate parsing, errors, and report logic |
| Contract fixture test | No | Confirm expected provider shape |
| Integration smoke test | Sometimes | Confirm real provider setup in a controlled environment |
| Production monitor | Yes | Track runtime provider health |

## 📚 Concept Walkthrough

A useful provider test suite covers expected and broken behavior.

| Scenario | Expected Behavior |
|---|---|
| Valid response | Parse quote and produce report |
| Missing field | Raise validation error |
| Timeout | Use allowed cache or fail temporary |
| Rate limit | Stop and tell caller to retry later |
| Secret handling | Never print or snapshot API keys |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Only testing happy paths | Broken provider behavior surprises you | Test missing fields and bad symbols |
| Calling live APIs in unit tests | Tests become flaky and may leak keys | Use mocks and fixtures |
| Snapshotting full responses | May capture secrets or private data | Assert only needed fields |
| Letting invalid input reach provider | Wastes calls and leaks bad requests | Validate before fetch |
| Treating mocks as proof of provider uptime | Mocks prove your code, not the provider | Separate integration checks |

## 💡 Reminder

A mock should make your assumptions testable, not pretend the real provider can never change.

## 🧼 Clean-Code Lens

- Give provider clients a small interface.
- Normalize and validate inputs before calling the client.
- Assert call arguments in tests.
- Keep fixture payloads fictional and minimal.
- Test error paths with the same seriousness as success paths.

## 🧪 Practice Tasks

1. Add a timeout test using a mock side effect.
2. Add a rate-limit test that raises a custom `RateLimitError`.
3. Add a fixture for a malformed JSON response.
4. Add a test proving API keys do not appear in report output.
5. Write a contract table for a two-quote batch endpoint.

## ✅ Knowledge Check

1. What is a provider contract?
2. Why are mocks useful for financial API unit tests?
3. Why does invalid symbol input avoid calling the provider?
4. What does `assert_called_once_with` prove in this lesson?
5. Why are mock tests not the same as live provider monitoring?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: expected response shape, mock client, input validation
  WATCH: call arguments, unit tests vs integration checks
END

PRACTICE
BEGIN
  ADD: timeout side effect, rate-limit error, malformed JSON fixture
  VERIFY: no secrets in report output
END
```

## 🔗 Resources

- [Official Python `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

## 🧭 Takeaways

- Provider contracts make API assumptions visible.
- Mocks keep unit tests fast, deterministic, and secret-free.
- Good API tests cover both valid responses and broken boundaries.

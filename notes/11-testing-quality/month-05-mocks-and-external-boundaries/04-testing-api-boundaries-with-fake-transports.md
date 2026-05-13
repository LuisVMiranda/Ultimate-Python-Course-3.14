# Testing API Boundaries With Fake Transports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small API client boundary without live network calls.
- Test request construction with a fake transport.
- Parse JSON responses safely.
- Keep tokens and URLs out of unnecessary failure output.

## 🧠 Layman Explanation

An API client is like a courier form: it prepares the destination, headers, payload, and timeout before handing the request to a delivery service.

In a test, you do not need the real delivery service. You need a safe stand-in that can inspect the form and hand back a prepared response.

> Key mental model: test your request contract with a fake transport, not with the public internet.

## 🌍 Why This Matters

API tests that use live services can fail because of Wi-Fi, service outages, rate limits, account settings, expiring tokens, or changing remote data. They can also leak private details into logs.

Professional test suites usually isolate API client logic with fake transports, contract tests, or dedicated integration environments. Beginners should start with deterministic fake transports.

## 📚 Concept Walkthrough

| Boundary Piece | What To Test Locally | What Not To Do In Unit Tests |
|---|---|---|
| URL | endpoint path and identifier handling | Call the real service |
| Headers | safe required headers | Print full secret tokens |
| Timeout | passed to the transport | Sleep for real time |
| JSON body | required fields and types | Trust arbitrary payload shape |
| Errors | translated to useful exceptions | Expose raw private responses |

This lesson uses `urllib.request.Request` to model request construction while still avoiding real network access.

## 💻 Code Example

Save this as `test_api_fake_transport.py`. Run it with `python test_api_fake_transport.py` or `pytest test_api_fake_transport.py`.

```python
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Protocol
from urllib.request import Request

import pytest


class ResponseLike(Protocol):
    status: int

    def read(self) -> bytes:
        """Return response bytes."""


class FakeResponse:
    def __init__(self, status: int, payload: dict[str, object]) -> None:
        self.status = status
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body


class FakeOpener:
    def __init__(self, response: FakeResponse) -> None:
        self.response = response
        self.requests: list[tuple[str, str | None, float]] = []

    def open(self, request: Request, timeout: float) -> ResponseLike:
        self.requests.append(
            (
                request.full_url,
                request.get_header("Authorization"),
                timeout,
            )
        )
        return self.response


@dataclass(frozen=True)
class CustomerSummary:
    customer_id: str
    open_cases: int


def fetch_customer_summary(
    customer_id: str,
    *,
    token: str,
    opener: FakeOpener,
    timeout: float = 2.0,
) -> CustomerSummary:
    if not customer_id or "/" in customer_id:
        raise ValueError("customer_id must be a simple identifier")
    if not token:
        raise ValueError("token is required")

    request = Request(
        f"https://support.example.invalid/customers/{customer_id}",
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": "python-course-tests/1.0",
        },
    )
    response = opener.open(request, timeout=timeout)

    if response.status != 200:
        raise RuntimeError("customer summary request failed")

    payload = json.loads(response.read().decode("utf-8"))
    if payload.get("customer_id") != customer_id:
        raise ValueError("response customer_id did not match request")

    return CustomerSummary(
        customer_id=customer_id,
        open_cases=int(payload["open_cases"]),
    )


def test_fetches_summary_through_fake_opener() -> None:
    opener = FakeOpener(
        FakeResponse(200, {"customer_id": "C-100", "open_cases": 4})
    )

    result = fetch_customer_summary(
        "C-100",
        token="fake-token",
        opener=opener,
        timeout=1.5,
    )

    assert result == CustomerSummary(customer_id="C-100", open_cases=4)
    assert opener.requests == [
        (
            "https://support.example.invalid/customers/C-100",
            "Bearer fake-token",
            1.5,
        )
    ]


def test_rejects_bad_identifier_before_transport_call() -> None:
    opener = FakeOpener(FakeResponse(200, {"customer_id": "C-100", "open_cases": 4}))

    with pytest.raises(ValueError, match="simple"):
        fetch_customer_summary("../C-100", token="fake-token", opener=opener)

    assert opener.requests == []


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The fake opener records the request shape. The response is local JSON bytes. The test never calls a real URL.

## ⚠️ Common Mistakes

- Running unit tests against a real API token.
- Letting tests depend on remote data that can change tomorrow.
- Logging full tokens or private URLs in assertion messages.
- Treating every response with status `200` as valid without checking required fields.
- Testing timeout behavior by waiting for actual slow network calls.

## 💡 Reminder

API unit tests should prove your boundary logic, not the internet.

## 🧼 Clean-Code Lens

- Keep transport objects small and replaceable.
- Build request data in one place.
- Validate identifiers before building URLs.
- Decode and validate JSON before returning domain objects.
- Use fictional domains such as `example.invalid` in tests and lessons.

## 🧪 Practice Tasks

1. Add a test for `response.status=500`.
2. Add a test for a mismatched `customer_id` in the response.
3. Change the fake opener to record the user-agent header.
4. Explain why `example.invalid` is safer than a real company domain.
5. Add a check that missing tokens fail before the opener is called.

## ✅ Knowledge Check

1. What does the fake opener replace?
2. Why does the test inspect the recorded URL?
3. Why should token values stay fictional in tests?
4. What does response validation protect against?
5. Why should timeout tests avoid real waiting?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: network transport, opener.open, external HTTP boundary
END

CHECK 2
BEGIN
  KEYWORDS: request contract, customer id path, no live call
END

CHECK 3
BEGIN
  KEYWORDS: no secrets, no production data, safe failure output
END

CHECK 4
BEGIN
  KEYWORDS: malformed payload, wrong id, missing fields, trust boundary
END

CHECK 5
BEGIN
  KEYWORDS: deterministic tests, fast feedback, fake timeout path
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: urllib.request](https://docs.python.org/3.14/library/urllib.request.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: urllib.parse](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official pytest documentation: tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html)

## 🧭 Takeaways

- Fake transports keep API tests local and deterministic.
- Request construction is behavior worth testing at the boundary.
- Response payloads still need validation.
- Tests should never require real tokens or live services.

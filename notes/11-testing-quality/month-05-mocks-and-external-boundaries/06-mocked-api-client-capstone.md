# Mocked API Client Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small API client boundary with an injected transport.
- Test successful JSON parsing, request construction, failure responses, and timeouts.
- Use mocks for interaction assertions without calling a real network.
- Run a deterministic capstone test suite from the command line.

## 🧠 Layman Explanation

This capstone is a practice version of a support-tool API client. The client prepares requests and understands responses, but the tests replace the delivery truck with a fake driver.

That means you can prove the client behaves correctly without needing credentials, Wi-Fi, a staging account, or a remote server.

> Key mental model: a tested API client owns request shape, response parsing, and safe error translation; the transport owns delivery.

## 🌍 Why This Matters

Backend, QA automation, data, DevOps, and support tooling roles often include API clients. A weak API client test suite either calls the real service too often or mocks so much that it proves nothing useful.

This capstone models the middle path: inject the external boundary, test behavior, assert a few meaningful interactions, and keep secrets fictional.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Test Focus |
|---|---|---|
| `SupportApiClient` | Build requests and parse responses | URLs, headers, status handling, payload validation |
| `Transport` protocol | Deliver requests | Replaced by mock or fake in tests |
| `FakeHttpResponse` | Local response object | Status and JSON bytes |
| `ApiClientError` | Safe failure message | Redaction and useful context |
| `--test` mode | Run deterministic tests | No network, no secrets |

The capstone intentionally uses a fictional `.invalid` domain and a fake token.

## 💻 Complete Capstone

Save this as `mocked_api_client_capstone.py`. Run the demo with `python mocked_api_client_capstone.py`. Run tests with `python mocked_api_client_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Protocol
from unittest.mock import Mock
from urllib.request import Request


class Transport(Protocol):
    def open(self, request: Request, timeout: float) -> "HttpResponse":
        """Open a prepared request and return a response-like object."""


class HttpResponse(Protocol):
    status: int

    def read(self) -> bytes:
        """Return raw response bytes."""


class ApiClientError(RuntimeError):
    pass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    title: str
    priority: str


class FakeHttpResponse:
    def __init__(self, status: int, payload: dict[str, object]) -> None:
        self.status = status
        self._payload = payload

    def read(self) -> bytes:
        return json.dumps(self._payload).encode("utf-8")


def redact_token(token: str) -> str:
    if len(token) <= 4:
        return "****"
    return token[:2] + "****" + token[-2:]


class SupportApiClient:
    def __init__(
        self,
        *,
        base_url: str,
        token: str,
        transport: Transport,
        timeout: float = 2.0,
    ) -> None:
        if not base_url.startswith("https://"):
            raise ValueError("base_url must use https")
        if not token:
            raise ValueError("token is required")
        if timeout <= 0:
            raise ValueError("timeout must be positive")

        self.base_url = base_url.rstrip("/")
        self.token = token
        self.transport = transport
        self.timeout = timeout

    def list_open_tickets(self, team: str) -> list[Ticket]:
        if not team or "/" in team:
            raise ValueError("team must be a simple identifier")

        request = Request(
            f"{self.base_url}/teams/{team}/tickets?status=open",
            headers={
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/json",
                "User-Agent": "python-course-quality-tests/1.0",
            },
        )

        try:
            response = self.transport.open(request, timeout=self.timeout)
        except TimeoutError as exc:
            safe_token = redact_token(self.token)
            raise ApiClientError(
                f"ticket list timed out for team={team}; token={safe_token}"
            ) from exc

        if response.status != 200:
            raise ApiClientError(f"ticket list failed with status {response.status}")

        payload = json.loads(response.read().decode("utf-8"))
        raw_tickets = payload.get("tickets")
        if not isinstance(raw_tickets, list):
            raise ApiClientError("ticket list response missing tickets")

        tickets: list[Ticket] = []
        for item in raw_tickets:
            if not isinstance(item, dict):
                raise ApiClientError("ticket item must be an object")
            tickets.append(
                Ticket(
                    ticket_id=str(item["id"]),
                    title=str(item["title"]),
                    priority=str(item["priority"]),
                )
            )
        return tickets


def build_demo_client() -> SupportApiClient:
    transport = Mock(spec_set=Transport)
    transport.open.return_value = FakeHttpResponse(
        200,
        {
            "tickets": [
                {"id": "T-10", "title": "Password reset queue", "priority": "high"},
                {"id": "T-11", "title": "Billing question", "priority": "normal"},
            ]
        },
    )
    return SupportApiClient(
        base_url="https://support.example.invalid",
        token="demo-token-1234",
        transport=transport,
        timeout=1.0,
    )


def run_demo() -> int:
    client = build_demo_client()
    for ticket in client.list_open_tickets("helpdesk"):
        print(f"{ticket.ticket_id}: {ticket.priority} - {ticket.title}")
    return 0


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def test_lists_open_tickets_and_builds_request() -> None:
    transport = Mock(spec_set=Transport)
    transport.open.return_value = FakeHttpResponse(
        200,
        {"tickets": [{"id": "T-1", "title": "Login issue", "priority": "high"}]},
    )
    client = SupportApiClient(
        base_url="https://support.example.invalid/",
        token="fake-token-1234",
        transport=transport,
        timeout=1.5,
    )

    tickets = client.list_open_tickets("helpdesk")

    assert tickets == [Ticket(ticket_id="T-1", title="Login issue", priority="high")]
    request = transport.open.call_args.args[0]
    assert request.full_url == "https://support.example.invalid/teams/helpdesk/tickets?status=open"
    assert request.get_header("Accept") == "application/json"
    assert request.get_header("Authorization") == "Bearer fake-token-1234"
    transport.open.assert_called_once()


def test_rejects_unsafe_team_before_transport_call() -> None:
    transport = Mock(spec_set=Transport)
    client = SupportApiClient(
        base_url="https://support.example.invalid",
        token="fake-token-1234",
        transport=transport,
    )

    import pytest

    with pytest.raises(ValueError, match="simple"):
        client.list_open_tickets("../admin")

    transport.open.assert_not_called()


def test_translates_timeout_and_redacts_token() -> None:
    transport = Mock(spec_set=Transport)
    transport.open.side_effect = TimeoutError("network stalled")
    client = SupportApiClient(
        base_url="https://support.example.invalid",
        token="fake-token-1234",
        transport=transport,
    )

    import pytest

    with pytest.raises(ApiClientError) as error:
        client.list_open_tickets("helpdesk")

    message = str(error.value)
    assert "fa****34" in message
    assert "fake-token-1234" not in message


def test_rejects_error_status() -> None:
    transport = Mock(spec_set=Transport)
    transport.open.return_value = FakeHttpResponse(503, {"error": "maintenance"})
    client = SupportApiClient(
        base_url="https://support.example.invalid",
        token="fake-token-1234",
        transport=transport,
    )

    import pytest

    with pytest.raises(ApiClientError, match="503"):
        client.list_open_tickets("helpdesk")


def test_rejects_malformed_payload() -> None:
    transport = Mock(spec_set=Transport)
    transport.open.return_value = FakeHttpResponse(200, {"items": []})
    client = SupportApiClient(
        base_url="https://support.example.invalid",
        token="fake-token-1234",
        transport=transport,
    )

    import pytest

    with pytest.raises(ApiClientError, match="missing tickets"):
        client.list_open_tickets("helpdesk")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mocked API client capstone")
    parser.add_argument("--test", action="store_true", help="run the capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

The demo uses a mock transport with prepared local data. The tests prove request shape, validation, timeout translation, token redaction, HTTP error handling, and malformed payload handling.

## ⚠️ Common Mistakes

- Calling a real API in `--test` mode.
- Hard-coding a real token in a fixture.
- Asserting only that `transport.open()` was called without checking parsed behavior.
- Trusting every JSON response just because it decoded successfully.
- Printing raw tokens inside timeout or authorization errors.

## 💡 Reminder

A strong API-client test suite checks both sides of the boundary: the request you send and the response behavior you promise.

## 🧼 Clean-Code Lens

- Keep the API client responsible for request and response contracts.
- Keep the transport replaceable.
- Use HTTPS endpoints for real clients and fictional `.invalid` domains in lessons.
- Redact tokens before they enter exceptions.
- Test invalid input before the transport is called.
- Prefer a few meaningful mock assertions over a long list of internal call checks.

## 🧪 Practice Tasks

1. Add a `close_ticket(ticket_id)` method that builds a request but still uses the fake transport in tests.
2. Add a test for a ticket item missing the `priority` field.
3. Add a retry wrapper around `list_open_tickets()` without sleeping in tests.
4. Change `redact_token()` and update the safety tests.
5. Write a short review note explaining which parts of the capstone are mocked and which parts are real.

## ✅ Knowledge Check

1. Why does the capstone inject `transport` instead of creating it inside `list_open_tickets()`?
2. What does the unsafe team test prove?
3. Why does the timeout test check that the raw token is absent?
4. What behavior does the malformed payload test protect?
5. Why is `transport.open.assert_called_once()` not enough by itself?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: replaceable boundary, fake transport, deterministic tests
END

CHECK 2
BEGIN
  KEYWORDS: validation before external call, path-like input blocked
END

CHECK 3
BEGIN
  KEYWORDS: secret redaction, logs, failure output, privacy
END

CHECK 4
BEGIN
  KEYWORDS: response contract, missing fields, safe exception
END

CHECK 5
BEGIN
  KEYWORDS: interaction alone weak, parsed result, request shape, failure paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: urllib.request](https://docs.python.org/3.14/library/urllib.request.html)
- [Official Python 3.14 documentation: unittest.mock](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official pytest documentation: assertions](https://docs.pytest.org/en/stable/how-to/assert.html)

## 🧭 Takeaways

- API clients should be testable without live services.
- Mock only the external transport, not the behavior you own.
- Redaction and validation are part of correctness.
- Capstone tests should cover success, invalid input, timeout, error status, and malformed payloads.

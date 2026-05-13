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

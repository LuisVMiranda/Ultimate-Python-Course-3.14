from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import pytest


class JsonTransport(Protocol):
    def get_json(self, url: str) -> dict[str, Any]:
        """Return decoded JSON for a URL-shaped request."""


@dataclass(frozen=True)
class TicketStatus:
    ticket_id: str
    status: str


class FakeTransport:
    def __init__(self, responses: dict[str, dict[str, Any]]) -> None:
        self.responses = responses
        self.requested_urls: list[str] = []

    def get_json(self, url: str) -> dict[str, Any]:
        self.requested_urls.append(url)
        if url not in self.responses:
            raise LookupError("fake transport has no response for this URL")
        return self.responses[url]


def load_ticket_status(ticket_id: str, transport: JsonTransport) -> TicketStatus:
    if not ticket_id or "/" in ticket_id:
        raise ValueError("ticket_id must be a simple non-empty identifier")

    url = f"https://support.example.invalid/tickets/{ticket_id}"
    payload = transport.get_json(url)

    if payload.get("id") != ticket_id:
        raise ValueError("response id did not match the requested ticket")
    if payload.get("status") not in {"open", "waiting", "closed"}:
        raise ValueError("response status is not recognized")

    return TicketStatus(ticket_id=ticket_id, status=str(payload["status"]))


def test_loads_ticket_status_with_fake_transport() -> None:
    fake = FakeTransport(
        {
            "https://support.example.invalid/tickets/T-100": {
                "id": "T-100",
                "status": "open",
            }
        }
    )

    result = load_ticket_status("T-100", fake)

    assert result == TicketStatus(ticket_id="T-100", status="open")
    assert fake.requested_urls == ["https://support.example.invalid/tickets/T-100"]


def test_rejects_unsafe_ticket_identifier() -> None:
    fake = FakeTransport({})

    with pytest.raises(ValueError, match="simple"):
        load_ticket_status("../secrets", fake)

    assert fake.requested_urls == []


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))

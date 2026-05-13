from __future__ import annotations

from dataclasses import dataclass
from unittest.mock import Mock

import pytest


class EmailGateway:
    def send_digest(self, recipient: str, subject: str, body: str) -> str:
        raise NotImplementedError


@dataclass(frozen=True)
class Digest:
    recipient: str
    open_tickets: int
    urgent_tickets: int


def build_digest_body(digest: Digest) -> str:
    return (
        f"Open tickets: {digest.open_tickets}\n"
        f"Urgent tickets: {digest.urgent_tickets}\n"
        "Review the urgent queue before the end of the shift."
    )


def notify_manager(gateway: EmailGateway, digest: Digest) -> str:
    if digest.open_tickets < 0 or digest.urgent_tickets < 0:
        raise ValueError("ticket counts cannot be negative")
    if digest.urgent_tickets > digest.open_tickets:
        raise ValueError("urgent tickets cannot exceed open tickets")

    subject = "Support queue digest"
    body = build_digest_body(digest)
    return gateway.send_digest(digest.recipient, subject, body)


def test_notifies_gateway_with_clear_digest() -> None:
    gateway = Mock(spec_set=EmailGateway)
    gateway.send_digest.return_value = "queued-001"

    result = notify_manager(
        gateway,
        Digest(recipient="manager@example.invalid", open_tickets=7, urgent_tickets=2),
    )

    assert result == "queued-001"
    gateway.send_digest.assert_called_once_with(
        "manager@example.invalid",
        "Support queue digest",
        "Open tickets: 7\nUrgent tickets: 2\nReview the urgent queue before the end of the shift.",
    )


def test_invalid_digest_does_not_call_gateway() -> None:
    gateway = Mock(spec_set=EmailGateway)

    with pytest.raises(ValueError, match="cannot exceed"):
        notify_manager(
            gateway,
            Digest(recipient="manager@example.invalid", open_tickets=1, urgent_tickets=3),
        )

    gateway.send_digest.assert_not_called()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))

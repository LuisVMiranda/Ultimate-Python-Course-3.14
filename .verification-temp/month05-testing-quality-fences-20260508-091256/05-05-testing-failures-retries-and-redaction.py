from __future__ import annotations

from dataclasses import dataclass
from unittest.mock import Mock

import pytest


class ProfileTransport:
    def get_profile(self, user_id: str, token: str) -> dict[str, object]:
        raise NotImplementedError


class ProfileClientError(RuntimeError):
    pass


@dataclass(frozen=True)
class Profile:
    user_id: str
    display_name: str


def redact_token(token: str) -> str:
    if len(token) <= 4:
        return "****"
    return token[:2] + "****" + token[-2:]


def load_profile(
    user_id: str,
    *,
    token: str,
    transport: ProfileTransport,
    attempts: int = 2,
) -> Profile:
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if not token:
        raise ValueError("token is required")

    last_error: Exception | None = None
    for _attempt in range(1, attempts + 1):
        try:
            payload = transport.get_profile(user_id, token)
            if payload.get("user_id") != user_id:
                raise ProfileClientError("profile response user_id mismatch")
            return Profile(user_id=user_id, display_name=str(payload["display_name"]))
        except TimeoutError as exc:
            last_error = exc

    safe_token = redact_token(token)
    raise ProfileClientError(
        f"profile request timed out after {attempts} attempt(s); token={safe_token}"
    ) from last_error


def test_retries_after_timeout_then_returns_profile() -> None:
    transport = Mock(spec_set=ProfileTransport)
    transport.get_profile.side_effect = [
        TimeoutError("temporary timeout"),
        {"user_id": "U-1", "display_name": "Case Reviewer"},
    ]

    result = load_profile(
        "U-1",
        token="abc12345",
        transport=transport,
        attempts=2,
    )

    assert result == Profile(user_id="U-1", display_name="Case Reviewer")
    assert transport.get_profile.call_count == 2


def test_redacts_token_when_retries_are_exhausted() -> None:
    transport = Mock(spec_set=ProfileTransport)
    transport.get_profile.side_effect = TimeoutError("temporary timeout")

    with pytest.raises(ProfileClientError) as error:
        load_profile(
            "U-1",
            token="abc12345",
            transport=transport,
            attempts=2,
        )

    message = str(error.value)
    assert "ab****45" in message
    assert "abc12345" not in message
    assert transport.get_profile.call_count == 2


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))

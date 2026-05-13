from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol

import pytest


class Clock(Protocol):
    def today_code(self) -> str:
        ...


@dataclass(frozen=True)
class FixedClock:
    code: str

    def today_code(self) -> str:
        return self.code


def review_mode_enabled() -> bool:
    return os.environ.get("SUPPORT_REVIEW_MODE", "off").strip().lower() == "on"


def build_review_label(ticket_code: str, clock: Clock) -> str:
    cleaned = ticket_code.strip().upper()
    if not cleaned:
        raise ValueError("ticket code is required")
    suffix = "review" if review_mode_enabled() else "normal"
    return f"{clock.today_code()}:{cleaned}:{suffix}"


def test_review_mode_defaults_to_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPPORT_REVIEW_MODE", raising=False)

    assert review_mode_enabled() is False


def test_review_mode_can_be_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPPORT_REVIEW_MODE", "on")

    assert review_mode_enabled() is True


def test_builds_label_with_fake_clock_and_enabled_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPPORT_REVIEW_MODE", "on")
    clock = FixedClock("2026-05-08")

    assert build_review_label(" ticket-9 ", clock) == "2026-05-08:TICKET-9:review"


def test_rejects_blank_ticket_without_reading_secret_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SUPPORT_REVIEW_MODE", "on")

    with pytest.raises(ValueError, match="ticket code is required"):
        build_review_label(" ", FixedClock("2026-05-08"))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
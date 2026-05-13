from __future__ import annotations

import pytest


ALLOWED_PRIORITIES = {"Low", "Normal", "High"}


def normalize_priority(raw_priority: str) -> str:
    cleaned = raw_priority.strip().title()
    if cleaned not in ALLOWED_PRIORITIES:
        raise ValueError("priority must be Low, Normal, or High")
    return cleaned


def needs_review(priority: str, wait_days: int) -> bool:
    if wait_days < 0:
        raise ValueError("wait days cannot be negative")
    cleaned_priority = normalize_priority(priority)
    return cleaned_priority == "High" and wait_days >= 2


def test_normalizes_priority_text() -> None:
    assert normalize_priority(" high ") == "High"


def test_rejects_unknown_priority() -> None:
    with pytest.raises(ValueError, match="priority must be"):
        normalize_priority("urgent")


def test_marks_slow_high_priority_ticket_for_review() -> None:
    assert needs_review("high", 2) is True


def test_keeps_fast_high_priority_ticket_on_track() -> None:
    assert needs_review("High", 1) is False


def test_rejects_negative_wait_days() -> None:
    with pytest.raises(ValueError, match="cannot be negative"):
        needs_review("Normal", -1)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
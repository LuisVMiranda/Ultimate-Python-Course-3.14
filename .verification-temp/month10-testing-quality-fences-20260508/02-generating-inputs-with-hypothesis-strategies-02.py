from __future__ import annotations

from hypothesis import given, strategies as st


ALLOWED_PRIORITIES = {"low", "normal", "high", "urgent"}


def normalize_priority(raw_priority: str) -> str:
    cleaned = raw_priority.strip().lower()
    if cleaned in ALLOWED_PRIORITIES:
        return cleaned
    return "normal"


valid_priority_text = st.sampled_from(["low", "normal", "high", "urgent"])
messy_priority_text = st.text(min_size=0, max_size=20)


@given(valid_priority_text)
def test_valid_priorities_survive_normalization(priority: str) -> None:
    assert normalize_priority(priority.upper()) == priority


@given(messy_priority_text)
def test_priority_normalization_always_returns_allowed_value(raw_priority: str) -> None:
    assert normalize_priority(raw_priority) in ALLOWED_PRIORITIES
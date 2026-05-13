from __future__ import annotations

import pytest


def normalize_category(raw_category: str) -> str:
    cleaned = raw_category.strip().lower().replace("_", "-")
    if not cleaned:
        raise ValueError("category is required")
    if cleaned not in {"billing", "technical", "account-access"}:
        raise ValueError("unknown category")
    return cleaned


def route_queue(category: str, priority: str) -> str:
    cleaned_category = normalize_category(category)
    cleaned_priority = priority.strip().title()
    if cleaned_priority not in {"Low", "Normal", "High"}:
        raise ValueError("unknown priority")
    if cleaned_priority == "High":
        return f"{cleaned_category}:rapid"
    return f"{cleaned_category}:standard"


@pytest.mark.parametrize(
    "raw_category, expected",
    [
        (" billing ", "billing"),
        ("TECHNICAL", "technical"),
        ("account_access", "account-access"),
    ],
    ids=["trims billing", "lowercases technical", "converts account separator"],
)
def test_normalizes_supported_categories(raw_category: str, expected: str) -> None:
    assert normalize_category(raw_category) == expected


@pytest.mark.parametrize(
    "category, priority, expected_queue",
    [
        ("billing", "High", "billing:rapid"),
        ("technical", "normal", "technical:standard"),
        ("account-access", " low ", "account-access:standard"),
    ],
    ids=["high billing", "normal technical", "low account"],
)
def test_routes_queue_by_category_and_priority(
    category: str,
    priority: str,
    expected_queue: str,
) -> None:
    assert route_queue(category, priority) == expected_queue


@pytest.mark.parametrize(
    "bad_category",
    ["", "shipping", "billing/support"],
    ids=["blank", "unsupported", "unsafe separator"],
)
def test_rejects_unsupported_categories(bad_category: str) -> None:
    with pytest.raises(ValueError):
        normalize_category(bad_category)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
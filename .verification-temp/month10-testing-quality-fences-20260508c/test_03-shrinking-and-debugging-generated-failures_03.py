from __future__ import annotations

from hypothesis import given, strategies as st


def make_ticket_slug(title: str) -> str:
    words = title.strip().lower().split()
    if not words:
        return "untitled"
    slug = "-".join(words)[:40].strip("-")
    return slug or "untitled"


@given(st.text(max_size=80))
def test_ticket_slug_is_never_empty(title: str) -> None:
    slug = make_ticket_slug(title)

    assert slug
    assert slug == slug.strip("-")
    assert len(slug) <= 40


def test_blank_title_regression_uses_untitled_slug() -> None:
    assert make_ticket_slug("   ") == "untitled"
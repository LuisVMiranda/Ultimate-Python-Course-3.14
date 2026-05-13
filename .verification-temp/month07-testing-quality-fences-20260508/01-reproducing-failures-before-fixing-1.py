from __future__ import annotations


def normalize_status(raw_status: str) -> str:
    status = raw_status.strip().lower().replace(" ", "-")
    allowed = {"new", "in-progress", "blocked", "resolved"}
    if status not in allowed:
        raise ValueError(f"unknown status: {raw_status!r}")
    return status


def build_ticket_label(ticket_id: str, raw_status: str) -> str:
    if not ticket_id.strip():
        raise ValueError("ticket_id is required")
    return f"{ticket_id.strip()}:{normalize_status(raw_status)}"


def test_reproduces_status_with_extra_spaces() -> None:
    assert build_ticket_label("T-100", " In Progress ") == "T-100:in-progress"


def test_rejects_blank_status() -> None:
    import pytest

    with pytest.raises(ValueError, match="unknown status"):
        build_ticket_label("T-101", "   ")


def test_rejects_blank_ticket_id() -> None:
    import pytest

    with pytest.raises(ValueError, match="ticket_id"):
        build_ticket_label("   ", "new")


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))

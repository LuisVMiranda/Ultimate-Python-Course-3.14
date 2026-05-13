from __future__ import annotations


def parse_status_update(raw_line: str) -> tuple[str, str]:
    parts = [part.strip() for part in raw_line.split(",", maxsplit=1)]
    if len(parts) != 2:
        raise ValueError("status update must contain ticket id and status")

    ticket_id, status = parts
    if not ticket_id:
        raise ValueError("ticket id is required")
    if not status:
        raise ValueError("status is required")

    normalized_status = status.lower().replace(" ", "-")
    allowed = {"new", "in-progress", "blocked", "resolved"}
    if normalized_status not in allowed:
        raise ValueError("status is not recognized")
    return ticket_id, normalized_status


def test_regression_blank_status_is_rejected() -> None:
    import pytest

    with pytest.raises(ValueError, match="status is required"):
        parse_status_update("T-200,   ")


def test_regression_status_with_spaces_is_normalized() -> None:
    assert parse_status_update("T-201, In Progress") == ("T-201", "in-progress")


def test_unknown_status_is_rejected() -> None:
    import pytest

    with pytest.raises(ValueError, match="not recognized"):
        parse_status_update("T-202, waiting")


def test_missing_comma_is_rejected() -> None:
    import pytest

    with pytest.raises(ValueError, match="must contain"):
        parse_status_update("T-203 resolved")


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))

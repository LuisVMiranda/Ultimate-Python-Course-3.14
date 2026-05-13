from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ImportRow:
    row_number: int
    email: str
    priority: str


def normalize_priority(priority: str) -> str:
    normalized = priority.strip().lower()
    aliases = {"critical": "urgent", "high": "urgent", "normal": "normal"}
    if normalized not in aliases:
        raise ValueError("priority must be critical, high, or normal")
    return aliases[normalized]


def summarize_row(row: ImportRow) -> str:
    if "@" not in row.email:
        raise ValueError(f"row {row.row_number}: email is invalid")
    return f"row={row.row_number};priority={normalize_priority(row.priority)}"


def test_summarizes_high_priority_row() -> None:
    row = ImportRow(row_number=7, email="learner@example.test", priority=" HIGH ")

    assert summarize_row(row) == "row=7;priority=urgent"


def test_error_message_names_row_without_echoing_email() -> None:
    import pytest

    row = ImportRow(row_number=8, email="not-an-email", priority="normal")

    with pytest.raises(ValueError, match="row 8: email is invalid") as error:
        summarize_row(row)

    assert "not-an-email" not in str(error.value)


def test_priority_error_is_specific() -> None:
    import pytest

    with pytest.raises(ValueError, match="priority must"):
        normalize_priority("immediate")


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__]))

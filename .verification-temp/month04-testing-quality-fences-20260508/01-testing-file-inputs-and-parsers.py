from __future__ import annotations

import csv
from dataclasses import dataclass
from io import StringIO
from pathlib import Path

import pytest


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    category: str
    priority: str


def normalize_priority(raw_priority: str) -> str:
    priority = raw_priority.strip().title()
    if priority not in {"Low", "Normal", "High"}:
        raise ValueError("priority must be Low, Normal, or High")
    return priority


def parse_tickets(csv_text: str) -> list[Ticket]:
    reader = csv.DictReader(StringIO(csv_text))
    required_columns = {"ticket_id", "category", "priority"}
    if reader.fieldnames is None:
        return []
    missing_columns = required_columns.difference(reader.fieldnames)
    if missing_columns:
        names = ", ".join(sorted(missing_columns))
        raise ValueError(f"missing required columns: {names}")

    tickets: list[Ticket] = []
    for line_number, row in enumerate(reader, start=2):
        ticket_id = row["ticket_id"].strip().upper()
        category = row["category"].strip().title()
        if not ticket_id:
            raise ValueError(f"line {line_number}: ticket_id is required")
        if not category:
            raise ValueError(f"line {line_number}: category is required")
        tickets.append(
            Ticket(
                ticket_id=ticket_id,
                category=category,
                priority=normalize_priority(row["priority"]),
            )
        )
    return tickets


def load_tickets(path: Path) -> list[Ticket]:
    return parse_tickets(path.read_text(encoding="utf-8"))


def test_parse_valid_ticket_csv() -> None:
    csv_text = "ticket_id,category,priority\nst-1,billing,high\nst-2,access,normal\n"

    tickets = parse_tickets(csv_text)

    assert tickets == [
        Ticket("ST-1", "Billing", "High"),
        Ticket("ST-2", "Access", "Normal"),
    ]


def test_parse_empty_csv_returns_no_tickets() -> None:
    assert parse_tickets("") == []


def test_parse_rejects_missing_column() -> None:
    csv_text = "ticket_id,priority\nst-1,high\n"

    with pytest.raises(ValueError, match="missing required columns: category"):
        parse_tickets(csv_text)


def test_parse_reports_line_number_for_blank_ticket_id() -> None:
    csv_text = "ticket_id,category,priority\n ,billing,high\n"

    with pytest.raises(ValueError, match="line 2: ticket_id is required"):
        parse_tickets(csv_text)


def test_load_tickets_reads_from_temporary_file(tmp_path: Path) -> None:
    ticket_file = tmp_path / "tickets.csv"
    ticket_file.write_text("ticket_id,category,priority\nst-3,hardware,low\n", encoding="utf-8")

    assert load_tickets(ticket_file) == [Ticket("ST-3", "Hardware", "Low")]


def test_load_tickets_raises_for_missing_file(tmp_path: Path) -> None:
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        load_tickets(missing_file)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
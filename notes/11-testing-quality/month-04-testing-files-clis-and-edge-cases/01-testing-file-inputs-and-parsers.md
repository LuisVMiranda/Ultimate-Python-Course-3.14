# Testing File Inputs And Parsers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why file-reading code needs focused tests.
- Build temporary input files with pytest's `tmp_path`.
- Separate parsing logic from filesystem access.
- Test valid rows, missing fields, and invalid values.
- Keep fixture data fictional and privacy-safe.

## 🧠 Layman Explanation

Testing file input is like checking a mailbox with practice letters before trusting it with real business mail. You want to know what your program does when the file is correct, when it is empty, and when someone writes the wrong thing.

The safest habit is to create tiny files inside a temporary test folder. The test owns that folder, so it does not depend on your desktop, downloads folder, or real customer data.

> Key mental model: file tests should create their own world, use it, and leave the real machine alone.

## 🌍 Why This Matters

Many useful Python programs start by reading CSV, JSON, log, or text files. In real jobs, bad input is normal: a column is missing, a value has extra spaces, a file is empty, or a person saved the wrong export.

| Risk | Professional Test Habit |
|---|---|
| Real private data leaks into tests | Use fictional fixture rows. |
| Test works only on one laptop | Create files under `tmp_path`. |
| Parser and file I/O are tangled | Test the pure parser separately from file loading. |
| Bad rows crash unclearly | Assert useful validation errors. |

## 📚 Concept Walkthrough

A file input test usually has three layers:

| Layer | Responsibility | Example Test |
|---|---|---|
| Raw parser | Convert text into rows or objects | "Two valid CSV rows become two records." |
| Validation | Reject incomplete or invalid data | "Blank ticket id raises `ValueError`." |
| File loader | Read from a path safely | "Missing file raises `FileNotFoundError`." |

The parser should not need to know where the file came from. The file loader should be small enough that tests can point it at a temporary file.

## 💻 Code Example: Test A CSV Loader

Save this as `test_ticket_loader.py`. Run it with `python test_ticket_loader.py` or `pytest test_ticket_loader.py`.

```python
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
```

Notice that the tests do not read from `Downloads`, `Documents`, or a shared network folder. The file test creates one small file for the exact behavior it wants to verify.

## ⚠️ Common Mistakes

- Reading a real spreadsheet or export from your personal computer in a test.
- Testing only the happy path where every row is perfect.
- Hiding validation errors behind broad `except Exception` blocks.
- Using real names, emails, phone numbers, or account numbers as fixture data.
- Letting one giant file test cover parsing, validation, reporting, and printing all at once.

## 💡 Reminder

Treat test input files as small controlled examples, not as copies of production data.

## 🧼 Clean-Code Lens

- Keep parsing functions small and deterministic.
- Put line numbers in validation errors when rows can fail.
- Use `Path.read_text(encoding="utf-8")` for simple text fixtures.
- Test bad input as deliberately as good input.
- Keep fixture rows fictional and minimal.

## 🧪 Practice Tasks

1. Add a test for an unsupported priority such as `"urgent"`.
2. Add a test for a blank category.
3. Add a test with extra spaces around valid values.
4. Change `parse_tickets()` to require a `source` column and update the tests.
5. Write a review note explaining which behaviors are parser tests and which are file-loader tests.

## ✅ Knowledge Check

1. Why is `tmp_path` safer than reading from a real folder?
2. What behavior does `parse_tickets()` test without touching the filesystem?
3. Why does the blank ticket test check the line number?
4. What private data should not appear in file fixtures?
5. Why is `load_tickets()` intentionally small?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: unsupported priority, blank category, whitespace normalization
  UPDATE: required column, tests
  REVIEW: parser boundary, loader boundary
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: temporary folder, pure parser, row diagnostics, fictional data, small I/O wrapper
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: csv](https://docs.python.org/3.14/library/csv.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official pytest documentation: tmp_path](https://docs.pytest.org/en/stable/how-to/tmp_path.html)

## 🧭 Takeaways

- File input tests should create their own tiny files.
- Parsers are easier to test when they accept text or simple data.
- Good validation errors help both learners and production maintainers.
- Privacy-safe fixture data is part of professional testing.

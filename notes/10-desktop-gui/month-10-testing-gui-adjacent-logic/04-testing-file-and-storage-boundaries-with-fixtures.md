# Testing File And Storage Boundaries With Fixtures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use temporary directories for file-boundary tests.
- Keep tests away from real user folders.
- Test CSV persistence through a small repository object.
- Explain why filesystem boundaries need security and privacy review.

## 🧠 Layman Explanation

A test should use a practice workspace, not your real desk. Temporary directories give each test a clean practice workspace that can be created, used, and removed safely.

When desktop apps save local files, tests must prove the app writes the right thing without risking the user's documents.

> Key mental model: tests should make their own sandbox before touching files.

## 🌍 Why This Matters

Desktop tools frequently import, export, cache, and save local data. A mistake can overwrite a user's file, leak private paths into logs, or make tests pass only on one developer's computer.

| Boundary | Risk | Safer Test Habit |
|---|---|---|
| User-selected file | Private path exposure | Use temporary fixture files |
| Save/export path | Accidental overwrite | Write inside `TemporaryDirectory` |
| CSV content | Bad headers or rows | Assert exact rows |
| Error message | Leaking full path | Return short user-facing messages |

## 📚 Concept Walkthrough

A fixture is known test data prepared for a test. It can be an in-memory object, a fake adapter, or a temporary file. The goal is repeatability.

| Fixture Type | Example | Best For |
|---|---|---|
| In-memory list | `list[Ticket]` | Pure logic tests |
| Temporary directory | `tempfile.TemporaryDirectory()` | File read/write tests |
| Fake repository | Small class with saved calls | Callback tests |
| Seed database | Fresh SQLite file | Repository integration tests |

## 💻 Code Example

```python
from dataclasses import dataclass
from pathlib import Path
import csv
import tempfile
import unittest


@dataclass(frozen=True)
class Ticket:
    ticket_id: int
    customer: str
    status: str


class TicketCsvRepository:
    headers = ["ticket_id", "customer", "status"]

    def save_all(self, path: Path, tickets: list[Ticket]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.headers)
            writer.writeheader()
            for ticket in tickets:
                writer.writerow({
                    "ticket_id": ticket.ticket_id,
                    "customer": ticket.customer,
                    "status": ticket.status,
                })

    def load_all(self, path: Path) -> list[Ticket]:
        with path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != self.headers:
                raise ValueError("Ticket CSV has unexpected columns.")
            return [
                Ticket(int(row["ticket_id"]), row["customer"], row["status"])
                for row in reader
            ]


class TicketCsvRepositoryTests(unittest.TestCase):
    def test_round_trip_uses_temporary_directory(self) -> None:
        repo = TicketCsvRepository()
        tickets = [Ticket(1, "Mina Cole", "new")]

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            repo.save_all(path, tickets)
            loaded = repo.load_all(path)

        self.assertEqual(loaded, tickets)

    def test_bad_headers_are_rejected(self) -> None:
        repo = TicketCsvRepository()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "tickets.csv"
            path.write_text("id,name\n1,Ada\n", encoding="utf-8")

            with self.assertRaises(ValueError):
                repo.load_all(path)


if __name__ == "__main__":
    unittest.main()
```

The repository test touches the filesystem, but only inside a temporary directory created by the test. It does not assume a desktop folder, username, or drive letter.

## ⚠️ Common Mistakes

- Writing test files to the project root and forgetting to clean them.
- Testing with files from a real personal folder.
- Accepting any CSV columns and silently loading wrong data.
- Printing full private paths in user-facing error messages.

## 💡 Reminder

Temporary fixtures are not just cleaner; they are safer and more portable.

## 🧼 Clean-Code Lens

- Pass paths into repositories instead of hiding them in globals.
- Validate headers before trusting file content.
- Use `encoding="utf-8"` and `newline=""` for CSV text files.
- Keep file tests deterministic and local.

## 🧪 Practice Tasks

1. Add a `priority` column and update the round-trip test.
2. Add a test for a row with a non-numeric ticket id.
3. Write a helper that converts a file exception into a short user-facing message without exposing the full path.

## ✅ Knowledge Check

1. Why should file tests use temporary directories?
2. What is a fixture?
3. Why should CSV headers be validated?
4. What private information might a full file path reveal?
5. Why is `newline=""` useful when working with CSV files?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: priority field and header
  WRITE: priority in DictWriter row
  ASSERT: loaded tickets equal original
END

TASK 2
BEGIN
  CREATE: CSV with ticket_id value like abc
  LOAD: repository
  EXPECT: ValueError
END

TASK 3
BEGIN
  INPUT: exception type
  RETURN: friendly message
  AVOID: full path, traceback, private folder names
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tempfile](https://docs.python.org/3.14/library/tempfile.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: csv](https://docs.python.org/3.14/library/csv.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Storage tests should create their own safe workspace.
- Repositories keep file behavior away from widget callbacks.
- Privacy-aware error messages matter even in local desktop apps.


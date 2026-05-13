# 01 - Local Storage Choices and SQLite Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why desktop apps often need local storage.
- Compare memory, text files, JSON, CSV, and SQLite.
- Describe SQLite in plain language before writing SQL.
- Choose a storage option based on the shape of the data.
- Name privacy and maintenance risks in local storage.

## 🧠 Layman Explanation

A desktop app without storage is like a whiteboard that gets wiped when the room closes. That is fine for a calculator, but not for a task tracker, notes tool, inventory viewer, or settings-heavy utility. Local storage lets the app remember useful information on the user's own computer.

SQLite is a small database stored in a normal file. You do not start a server. You open a file, ask structured questions with SQL, save changes, and close the connection when finished.

> Mental model: SQLite is a filing cabinet in one file, and SQL is the labeled request form you use to add, update, and find records.

## 🌍 Why This Matters

Many professional desktop tools are not huge enterprise systems. They are local apps that help a clinic, lab, classroom, warehouse, finance team, support desk, or solo professional manage records. Those records must survive restarts, stay searchable, and avoid accidental corruption.

Choosing storage badly creates real problems. A plain text file is easy to start with but hard to query. JSON is friendly for settings but awkward for thousands of records. CSV works for tables, but it does not enforce relationships or constraints. SQLite fits many desktop utilities because it is local, structured, and included with Python.

## 📚 Concept Walkthrough

| Storage Choice | Good Fit | Weak Fit |
|---|---|---|
| In memory | Temporary calculations, previews, test doubles | Anything that must survive restart |
| Text file | Logs, simple exported reports | Structured records with multiple fields |
| JSON file | Settings, small nested documents | Frequent searching, filtering, and partial updates |
| CSV file | Spreadsheet-like imports and exports | App-owned data with constraints |
| SQLite database | Local records, searches, updates, small app databases | Huge multi-user systems needing a dedicated server |

SQLite is still a real database. It can create tables, enforce simple constraints, use transactions, and query rows with filters and sorting. The difference is deployment: it lives in a file that your Python program opens directly.

## 💻 Code Example: Choosing Storage by Need

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class StorageDecision:
    choice: str
    reason: str


def choose_storage(records: int, needs_search: bool, user_edits_often: bool) -> StorageDecision:
    if records <= 0:
        raise ValueError("records must be positive")
    if records < 20 and not needs_search:
        return StorageDecision("JSON", "Small structured settings or drafts are easy to read.")
    if needs_search or user_edits_often:
        return StorageDecision("SQLite", "Queries and updates should stay structured and reliable.")
    return StorageDecision("CSV", "Flat rows are useful when spreadsheet export matters most.")


def main() -> None:
    decision = choose_storage(records=500, needs_search=True, user_edits_often=True)
    print(f"Use {decision.choice}: {decision.reason}")


if __name__ == "__main__":
    main()
```

This example does not pretend that a simple function can replace engineering judgment. It gives you a habit: decide based on data shape, search needs, update frequency, and user risk.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Saving everything as one giant string | Hard to search or validate | Store records with fields |
| Using CSV as the app's main database | Updates and constraints become fragile | Use CSV for import/export |
| Hiding data in a mystery folder | Users and support teams cannot reason about it | Choose an explicit app data path |
| Logging full private values | Local logs can leak sensitive data | Log counts, statuses, or safe summaries |
| Treating local data as harmless | Local files can contain private work | Validate, minimize, and document storage |

## 💡 Reminder

Storage is part of the user experience. A reliable app remembers the right things, in the right shape, without surprising the user.

## 🧼 Clean-Code Lens

- Keep storage decisions visible in a small design note or README.
- Separate storage code from button callbacks.
- Store records as fields, not as mashed-together display strings.
- Prefer SQLite when users need searching, updating, and durable structured data.
- Keep examples fictional and avoid storing real personal data during practice.

## 🧪 Practice Tasks

1. List three desktop app ideas that only need JSON settings.
2. List three desktop app ideas that would benefit from SQLite.
3. Explain why CSV is useful for exporting but risky as the only app database.
4. Write a storage decision table for a local appointment tracker.
5. Add a privacy note for what the appointment tracker should never log.

## ✅ Knowledge Check

1. Why is in-memory state not enough for a notes manager?
2. What makes SQLite different from a separate database server?
3. When is JSON a better choice than SQLite?
4. Why should CSV usually be treated as import/export format?
5. What local privacy risk appears even without networking?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: preferences, window size, recent filter, small data
END

TASK 2
BEGIN
  CONSIDER: records, search, update, sort, history
END

TASK 3
BEGIN
  CONSIDER: flat rows, no constraints, overwrite risk, spreadsheet sharing
END

TASK 4
BEGIN
  CONSIDER: appointment fields, queries, status, dates, privacy
END

TASK 5
BEGIN
  CONSIDER: names, contact details, notes, full paths, safe counts only
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: restart, file database, small settings, export boundary, local private files
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [SQLite documentation](https://www.sqlite.org/docs.html)

## 🧭 Takeaways

- Desktop apps need storage when work must survive restart.
- SQLite is a local database in a file, not a separate server.
- JSON is excellent for small settings, while CSV is better for exchange.
- SQLite fits searchable, editable, structured local records.
- Local data can still be private and deserves careful handling.

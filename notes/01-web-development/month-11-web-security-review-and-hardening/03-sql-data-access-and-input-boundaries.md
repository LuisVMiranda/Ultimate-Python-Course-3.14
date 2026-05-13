# SQL, Data Access, and Input Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain SQL injection in everyday language.
- Use parameterized SQLite queries for user-provided values.
- Allowlist sort fields and directions instead of interpolating raw input.
- Bound pagination values to protect reliability.
- Review data-access helpers for privacy and authorization mistakes.

## 🧠 Layman Explanation

SQL injection is what happens when an app lets a user's words become part of a database command. It is like asking someone for a shipping address and letting them write instructions to your warehouse workers on the same line.

Parameterized queries keep values separate from instructions. The database receives the command shape first, then the values that fill safe placeholders.

> Key mental model: user input may be data, but it must not become database syntax.

Not every SQL risk is about values. Table names, column names, sort directions, and limits need allowlists or bounds because placeholders are for values, not SQL structure.

## 🌍 Why This Matters

Most useful web apps store data. Notes, tasks, profiles, invoices, job applications, comments, reports, and session records all become database rows. A single unsafe query can leak private records, corrupt data, or make a feature unreliable under unusual input.

Professional teams expect backend developers to keep SQL construction boring, explicit, and testable. Boring data access is a security feature.

## 📚 Concept Walkthrough

| Boundary | Risk | Safer Habit |
|---|---|---|
| Search text | User changes query logic | Use placeholders like `?` |
| Record id | User accesses another user's row | Query by both `id` and `owner_id` |
| Sort field | User injects column syntax | Map public options to known column names |
| Sort direction | User changes SQL structure | Allow only `ASC` or `DESC` |
| Page size | User requests too much work | Clamp to a small maximum |
| Error message | Query details leak | Return generic public errors and log carefully |

Parameterized queries are necessary, but not the whole review. Authorization and privacy checks belong near data access too.

## 💻 Code Example

This repository helper keeps SQL structure controlled while still accepting useful search, sort, and pagination input.

```python
from dataclasses import dataclass
import sqlite3


SORT_FIELDS = {
    "created": "created_at",
    "title": "title",
}

SORT_DIRECTIONS = {
    "asc": "ASC",
    "desc": "DESC",
}


@dataclass(frozen=True)
class NoteSummary:
    note_id: int
    title: str
    created_at: str


def bounded_int(value: str, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(value)
    except ValueError:
        return default
    return max(minimum, min(parsed, maximum))


def list_notes(
    connection: sqlite3.Connection,
    owner_id: int,
    search: str,
    sort_by: str,
    direction: str,
    page: str,
    page_size: str,
) -> list[NoteSummary]:
    column = SORT_FIELDS.get(sort_by, "created_at")
    sql_direction = SORT_DIRECTIONS.get(direction, "DESC")
    safe_page = bounded_int(page, default=1, minimum=1, maximum=10_000)
    safe_size = bounded_int(page_size, default=20, minimum=1, maximum=50)
    offset = (safe_page - 1) * safe_size
    pattern = f"%{search.strip()}%"

    rows = connection.execute(
        f"""
        SELECT id, title, created_at
        FROM notes
        WHERE owner_id = ? AND title LIKE ?
        ORDER BY {column} {sql_direction}
        LIMIT ? OFFSET ?
        """,
        (owner_id, pattern, safe_size, offset),
    ).fetchall()

    return [
        NoteSummary(note_id=row[0], title=row[1], created_at=row[2])
        for row in rows
    ]


def get_owned_note_body(
    connection: sqlite3.Connection,
    owner_id: int,
    note_id: int,
) -> str | None:
    row = connection.execute(
        "SELECT body FROM notes WHERE id = ? AND owner_id = ?",
        (note_id, owner_id),
    ).fetchone()
    if row is None:
        return None
    return str(row[0])
```

The formatted SQL string is acceptable here only because `column` and `sql_direction` come from allowlists. User-controlled values still go through placeholders.

## ⚠️ Common Mistakes

- Using placeholders for values but interpolating a raw sort field.
- Loading by `id` first and checking ownership later in scattered code.
- Returning different public errors that reveal whether another user's record exists.
- Letting `limit=1000000` create unnecessary load.
- Logging full SQL statements with private values.
- Treating SQLite examples as less important because they are "local."

## 💡 Reminder

Placeholders protect values. All SQL structure needs explicit code-owned choices.

## 🧼 Clean-Code Lens

- Put sort allowlists beside query helpers.
- Use `get_owned_*` function names when ownership is part of the contract.
- Clamp pagination in one helper.
- Keep SQL readable with small repository functions.
- Test malicious-looking input as normal data.

## 🧪 Practice Tasks

1. Add allowlisted sorting to an earlier notes or task list.
2. Clamp page size to a maximum of 50.
3. Write a `get_owned_note_body()` helper that returns `None` for missing or unauthorized rows.
4. Test that a search value containing quotes does not change the query structure.
5. Test that an unknown sort field falls back to a safe default.
6. Write a review note explaining why SQL structure cannot come from raw query strings.

## ✅ Knowledge Check

1. What problem do parameterized queries solve?
2. Why can a sort column not be passed as a normal placeholder value?
3. Why should ownership checks happen inside the data-access query?
4. What reliability risk comes from an unbounded page size?
5. Why should public database errors be generic?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: values stay separate from SQL instructions
  CONSIDER: identifiers are SQL structure, not values
  CONSIDER: id plus owner_id prevents cross-account reads
  CONSIDER: large limits cause load and slow responses
  WATCH: public errors can leak record existence
END
```

## 🔗 Resources

- [Official Python documentation: sqlite3](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## 🧭 Takeaways

- User input should never become SQL syntax.
- Parameterize values and allowlist structure.
- Data-access code should enforce ownership, not merely fetch records.

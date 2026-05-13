# 03 - SQL Injection and Safe Data Access

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain SQL injection in beginner-friendly language.
- Use parameterized queries with Python's `sqlite3`.
- Distinguish query values from query structure.
- Apply allowlists when users choose sort fields or report modes.
- Review data-access code for unsafe string-built SQL.

## 🧠 Layman Explanation

SQL injection happens when a program mixes a user's words into a database command as if the words were trusted instructions. It is like letting a customer write part of a warehouse order form and then sending it to the warehouse without checking where the customer text ends and the real command begins.

The safer habit is to keep the command shape fixed and pass user values separately. The database driver then treats those values as data, not as SQL code.

> Mental model: query templates are instructions; user values are cargo.

## 🌍 Why This Matters

Database-backed applications store accounts, invoices, support tickets, notes, audit logs, and operational settings. Unsafe query construction can expose or change data across users. Even small internal tools need safe data access because internal mistakes still create real incidents.

Professional Python code should use parameterized queries, least-privilege database accounts, input validation, explicit authorization checks, and tests around data-access boundaries.

## 📚 Concept Walkthrough

| Review Topic | Risky Pattern | Safer Pattern |
|---|---|---|
| Search value | `f"... WHERE name = '{name}'"` | `WHERE name = ?` with bound value |
| Numeric ID | Concatenating route IDs into SQL | Parse integer, bind as parameter |
| Sort field | Trusting raw field name | Map user choice through an allowlist |
| Table name | Accepting table from request | Avoid dynamic table choice or allowlist strictly |
| Authorization | Query by record ID only | Query by record ID and current user |
| Errors | Returning raw database errors | Log safely, show generic public message |

Parameterized queries protect values. They do not automatically protect SQL structure such as column names, table names, or sort directions. Use allowlists for those choices.

## 💻 Code Example

```python
from __future__ import annotations

import sqlite3
from dataclasses import dataclass


SORT_COLUMNS = {"title": "title", "created": "created_at"}
SORT_DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    title: str


def setup_database() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE notes(note_id INTEGER, owner_id INTEGER, title TEXT, created_at TEXT)")
    connection.executemany(
        "INSERT INTO notes VALUES(?, ?, ?, ?)",
        [
            (1, 10, "incident checklist", "2026-05-01"),
            (2, 10, "release notes", "2026-05-02"),
            (3, 20, "private roadmap", "2026-05-03"),
        ],
    )
    return connection


def list_notes(connection: sqlite3.Connection, owner_id: int, sort_by: str, direction: str) -> list[Note]:
    column = SORT_COLUMNS.get(sort_by)
    order = SORT_DIRECTIONS.get(direction.lower())
    if column is None or order is None:
        raise ValueError("unsupported sort option")

    rows = connection.execute(
        f"SELECT note_id, owner_id, title FROM notes WHERE owner_id = ? ORDER BY {column} {order}",
        (owner_id,),
    ).fetchall()
    return [Note(note_id=row[0], owner_id=row[1], title=row[2]) for row in rows]


if __name__ == "__main__":
    db = setup_database()
    for note in list_notes(db, owner_id=10, sort_by="created", direction="desc"):
        print(f"{note.note_id}: {note.title}")
```

The `ORDER BY` clause uses a controlled allowlist because placeholders bind values, not SQL identifiers. The `owner_id = ?` condition keeps the data-access example tied to authorization thinking.

## ⚠️ Common Mistakes

- Using f-strings or concatenation for SQL values.
- Believing validation alone replaces parameterized queries.
- Forgetting that dynamic column names need an allowlist.
- Fetching a record by ID and checking ownership later, after sensitive data is already loaded.
- Returning raw SQL error messages to users.
- Reusing an admin-level database connection for every application action.

## 💡 Reminder

Bind user values as data, and allowlist any user choice that changes query structure.

## 🧼 Clean-Code Lens

- Keep database access in small functions with clear inputs.
- Make ownership filters part of the query when possible.
- Use named constants for allowed sort fields and modes.
- Return simple domain objects instead of raw database rows when that improves clarity.
- Test both accepted and rejected query options.

## 🧪 Practice Tasks

1. Add a search term parameter that uses `LIKE ?` with a safely prepared pattern.
2. Add a rejected test case for `sort_by="title; DROP TABLE notes"`.
3. Explain why `ORDER BY ?` is not the right solution for column names.
4. Add a `get_note_for_owner()` function that returns one note only when the owner matches.
5. Write a review note for code that builds SQL with a route parameter.

## ✅ Knowledge Check

1. What is SQL injection in plain language?
2. Why are placeholders safer than string-built SQL values?
3. Why do sort columns need allowlists?
4. Why should ownership often be checked inside the query?
5. What should a public error message avoid revealing?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: user text becomes database instruction
END

CHECK 2
BEGIN
  CONSIDER: bind values, separate data from command shape
END

CHECK 3
BEGIN
  CONSIDER: SQL identifiers, structure, controlled mapping
END

CHECK 4
BEGIN
  CONSIDER: least data loaded, object ownership, server-side authorization
END

CHECK 5
BEGIN
  CONSIDER: schema, query text, stack trace, sensitive records
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3`](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP Query Parameterization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Query_Parameterization_Cheat_Sheet.html)

## 🧭 Takeaways

- Parameterized queries keep values separate from SQL instructions.
- Dynamic SQL structure needs strict allowlists.
- Safe data access and authorization belong together.

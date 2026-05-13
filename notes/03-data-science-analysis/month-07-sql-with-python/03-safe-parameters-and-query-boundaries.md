# Safe Parameters And Query Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why SQL built from unchecked user text is dangerous.
- Use placeholders to bind values safely in `sqlite3`.
- Distinguish SQL values from SQL identifiers like column names.
- Apply allowlists for dynamic sorting and grouping.
- Design query functions that protect privacy, correctness, and maintainability.

## 🧠 Layman Explanation

Imagine filling out a form at a bank. The form has fixed labels, and you write values into the blanks. You should not be able to rewrite the form itself.

SQL placeholders work like those safe blanks. The SQL structure stays fixed, and Python sends values separately. That prevents a search term, region name, or plan name from becoming part of the SQL instructions.

> Key mental model: bind values with placeholders; allowlist structure when the SQL shape must change.

## 🌍 Why This Matters

Analysts often build small tools for filtering reports: choose a date range, region, plan, category, or sort order. If those inputs are pasted directly into SQL, a malicious or accidental value can change the query. Even internal tools need safe boundaries because mistakes can leak data, delete records, or create false reports.

This lesson uses support-ticket filters. The examples treat user input, report filters, and identifiers as security-sensitive boundaries.

## 📚 Concept Walkthrough

| Input Type | Example | Safe Pattern |
|---|---|---|
| Value | `"North"` region | Placeholder such as `?` |
| Number | Minimum ticket age | Validate type, then placeholder |
| Sort column | `age_hours` | Allowlist known column names |
| Sort direction | `DESC` | Allowlist `ASC` or `DESC` |
| Table name | `tickets` | Usually do not make this dynamic for beginners |

Placeholders protect values. They do not protect SQL keywords, table names, or column names. For those structural pieces, use a small allowlist and reject everything else.

## 💻 Code Example

```python
from __future__ import annotations

import sqlite3


ALLOWED_SORT_COLUMNS = {
    "age": "age_hours",
    "priority": "priority",
    "category": "category",
}


def setup_tickets(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE tickets (
            ticket_id INTEGER PRIMARY KEY,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            region TEXT NOT NULL,
            status TEXT NOT NULL,
            age_hours REAL NOT NULL CHECK (age_hours >= 0)
        )
        """
    )
    connection.executemany(
        """
        INSERT INTO tickets
            (ticket_id, category, priority, region, status, age_hours)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (1, "Billing", "High", "North", "open", 30.0),
            (2, "Login", "Low", "North", "closed", 2.0),
            (3, "Bug", "High", "South", "open", 14.0),
            (4, "Question", "Medium", "West", "open", 6.0),
        ],
    )


def normalize_direction(direction: str) -> str:
    normalized = direction.strip().upper()
    if normalized not in {"ASC", "DESC"}:
        raise ValueError("Sort direction must be ASC or DESC.")
    return normalized


def find_tickets(
    connection: sqlite3.Connection,
    region: str,
    minimum_age_hours: float,
    sort_key: str = "age",
    direction: str = "DESC",
) -> list[tuple[int, str, str, float]]:
    if minimum_age_hours < 0:
        raise ValueError("Minimum age cannot be negative.")
    if sort_key not in ALLOWED_SORT_COLUMNS:
        raise ValueError("Unsupported sort key.")

    sort_column = ALLOWED_SORT_COLUMNS[sort_key]
    sort_direction = normalize_direction(direction)

    rows = connection.execute(
        f"""
        SELECT ticket_id, category, priority, age_hours
        FROM tickets
        WHERE region = ? AND status = ? AND age_hours >= ?
        ORDER BY {sort_column} {sort_direction}, ticket_id ASC
        """,
        (region, "open", minimum_age_hours),
    ).fetchall()

    return [
        (int(ticket_id), str(category), str(priority), float(age_hours))
        for ticket_id, category, priority, age_hours in rows
    ]


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as con:
        setup_tickets(con)
        print(find_tickets(con, region="North", minimum_age_hours=4, sort_key="age"))
```

The f-string is used only after `sort_column` and `sort_direction` come from allowlists. The values in the `WHERE` clause still use placeholders.

## 🔐 Boundary Table

| Boundary | Risk | Better Habit |
|---|---|---|
| Search text | SQL injection or broken query | Bind with `?` |
| Minimum age | Negative or impossible filter | Validate before querying |
| Sort key | User changes SQL structure | Map friendly names to known columns |
| Public output | Raw tickets reveal private patterns | Aggregate or redact before sharing |
| Error messages | Internal table names leak | Raise clear, limited messages |

## ⚠️ Common Mistakes

- Using f-strings for values in `WHERE` clauses.
- Thinking placeholders can replace table or column names.
- Accepting any `ORDER BY` column from a request parameter.
- Logging full query inputs that may contain private data.
- Returning raw records when the report only needs aggregate counts.

## 💡 Reminder

If the SQL shape changes, use an allowlist. If only the value changes, use a placeholder.

## 🧼 Clean-Code Lens

- Keep allowlists small and close to the query they protect.
- Validate numbers before sending them to the database.
- Prefer friendly filter names over exposing raw column names to callers.
- Keep query functions free of printing and logging private values.
- Add tests for rejected sort keys and rejected directions.

## 🧪 Practice Tasks

1. Add an allowlisted sort key for `ticket_id`.
2. Add a `priority` filter using a placeholder.
3. Reject blank region strings before querying.
4. Add a test case for a malicious-looking sort key.
5. Rewrite the result as aggregate counts instead of raw ticket rows.

## ✅ Knowledge Check

1. Why are placeholders safer than formatting values into SQL?
2. Why can a placeholder not safely replace a column name?
3. What is an allowlist?
4. Why should report tools avoid logging raw private filters?
5. What should happen when a caller asks for an unsupported sort key?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: bound values, SQL structure, known-good choices, privacy, rejection
  WATCH: f-string values, exposed column names
END

PRACTICE
BEGIN
  ADD: ticket_id map, priority value, blank validation, malicious key test, aggregate output
  KEEP: placeholders for values
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` placeholders guide](https://docs.python.org/3.14/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [SQLite expression documentation](https://www.sqlite.org/lang_expr.html)

## 🧭 Takeaways

- Placeholders protect values from becoming SQL instructions.
- SQL identifiers need allowlists, not placeholders.
- Safe query boundaries are part of analyst professionalism, not only backend security.

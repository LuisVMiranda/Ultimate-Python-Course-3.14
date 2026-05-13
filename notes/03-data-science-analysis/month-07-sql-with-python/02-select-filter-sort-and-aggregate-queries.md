# Select, Filter, Sort, And Aggregate Queries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `SELECT` queries to answer analyst questions.
- Filter rows with `WHERE` and sort results with `ORDER BY`.
- Group rows with `GROUP BY` and calculate aggregate metrics.
- Convert database rows into clear Python structures.
- Recognize when a query result needs validation before reporting.

## 🧠 Layman Explanation

A database query is a carefully worded question. Instead of scrolling through rows by hand, you ask the database: "Show me the active Pro customers," "Count tickets by priority," or "Calculate revenue by region."

SQL gives the question a stable shape. Python sends the question, receives the rows, and turns the result into a report, chart input, or testable data structure.

> Key mental model: SQL finds and summarizes rows; Python validates, formats, tests, and explains the answer.

## 🌍 Why This Matters

Analysts are often judged by the quality of their questions. A query that forgets a filter, sorts in the wrong direction, or groups at the wrong level can change a business decision. A professional workflow names the business question, writes the SQL, checks the row count, and explains limits.

This lesson uses ticket data from a synthetic support team. The same pattern applies to sales pipelines, marketing campaigns, inventory, finance reconciliations, quality audits, and product analytics.

## 📚 Concept Walkthrough

| SQL Part | Plain Meaning | Example Analyst Use |
|---|---|---|
| `SELECT` | Choose columns to return | Show ticket category and priority |
| `FROM` | Choose the table | Read from `tickets` |
| `WHERE` | Keep only matching rows | Only unresolved tickets |
| `ORDER BY` | Sort the result | Highest age first |
| `GROUP BY` | Summarize by category | Count tickets per priority |
| `COUNT`, `AVG`, `SUM` | Aggregate rows | Volume, average age, total value |

The database should do row filtering and aggregation when possible. Python should not fetch every row just to count simple groups unless the dataset is tiny and the teaching goal is different.

## 💻 Code Example

```python
from __future__ import annotations

import sqlite3


def setup_ticket_database(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE tickets (
            ticket_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            age_hours REAL NOT NULL CHECK (age_hours >= 0)
        )
        """
    )
    connection.executemany(
        """
        INSERT INTO tickets
            (ticket_id, customer_id, category, priority, status, age_hours)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (101, 1, "Billing", "High", "open", 31.5),
            (102, 1, "Login", "Medium", "closed", 3.0),
            (103, 2, "Bug", "High", "open", 12.0),
            (104, 3, "Question", "Low", "open", 5.5),
            (105, 4, "Billing", "Medium", "closed", 9.0),
        ],
    )


def summarize_open_tickets(connection: sqlite3.Connection) -> list[dict[str, object]]:
    connection.row_factory = sqlite3.Row
    rows = connection.execute(
        """
        SELECT
            priority,
            COUNT(*) AS ticket_count,
            ROUND(AVG(age_hours), 2) AS average_age_hours,
            MAX(age_hours) AS oldest_ticket_hours
        FROM tickets
        WHERE status = ?
        GROUP BY priority
        ORDER BY oldest_ticket_hours DESC
        """,
        ("open",),
    ).fetchall()

    return [
        {
            "priority": row["priority"],
            "ticket_count": row["ticket_count"],
            "average_age_hours": row["average_age_hours"],
            "oldest_ticket_hours": row["oldest_ticket_hours"],
        }
        for row in rows
    ]


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as con:
        setup_ticket_database(con)
        for summary in summarize_open_tickets(con):
            print(summary)
```

This example uses `sqlite3.Row` so rows can be read by column name. That makes the Python transformation less fragile than relying only on tuple positions.

## 📊 Query Review Checklist

| Review Question | Why It Matters |
|---|---|
| What exact business question does this query answer? | Prevents vague reports |
| Are required filters present? | Avoids mixing closed and open records |
| Is grouping at the right level? | Prevents duplicated or hidden totals |
| Are sorted results stable? | Makes reports repeatable |
| Are counts visible beside averages? | Keeps sample size in view |

## ⚠️ Common Mistakes

- Selecting more columns than the report needs.
- Reporting an average without a count.
- Forgetting the `WHERE` clause that defines the business question.
- Grouping by a column with inconsistent spelling or dirty categories.
- Trusting a query before checking whether the result is empty or unexpectedly large.

## 💡 Reminder

Every query should have a plain-English question attached to it. If you cannot say the question, the SQL is probably not ready.

## 🧼 Clean-Code Lens

- Keep query functions focused on one question.
- Return structured Python data instead of printing inside query functions.
- Use `sqlite3.Row` when named access improves readability.
- Check empty result sets before writing confident narratives.
- Keep SQL formatting readable and aligned.

## 🧪 Practice Tasks

1. Add a query that counts tickets by `category`.
2. Add a filter for only `High` priority tickets.
3. Add `COUNT(*)` beside every average.
4. Rewrite the report output as a sentence for a support manager.
5. Add a validation check that warns when no open tickets are found.

## ✅ Knowledge Check

1. What does `WHERE` do in a query?
2. Why should averages usually be reported with counts?
3. What does `GROUP BY` change about the result?
4. Why can `sqlite3.Row` make Python code clearer?
5. What should you check before trusting an empty query result?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: filtering, sample size, aggregation level, named columns, empty result
  WATCH: average without count, missing status filter
END

PRACTICE
BEGIN
  ADD: category count, priority filter, count column, manager sentence, empty warning
  KEEP: one query per business question
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [SQLite SELECT documentation](https://www.sqlite.org/lang_select.html)
- [SQLite aggregate functions](https://www.sqlite.org/lang_aggfunc.html)

## 🧭 Takeaways

- SQL is a precise way to ask repeatable data questions.
- Filters, grouping, sorting, and counts shape the meaning of a result.
- Python should turn query results into clear, tested reporting structures.

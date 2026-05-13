# Joining Tables For Analysis

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why analysts split data across related tables.
- Use SQL joins to combine customers, tickets, and invoices for analysis.
- Choose between inner joins and left joins based on the question.
- Check join counts before trusting an aggregate result.
- Produce joined summaries without exposing raw private records.

## 🧠 Layman Explanation

Joining tables is like matching receipts to customers. One table says who the customer is. Another table says what happened. A join brings the matching facts together for a specific question.

If you match on the wrong field, the story changes. Two customers can share a name, but a stable `customer_id` should identify exactly one customer. That is why IDs matter.

> Key mental model: a join is a relationship check before it is a report.

## 🌍 Why This Matters

Professional data analysis rarely uses one perfect table. You may need customers from a CRM, tickets from support software, invoices from billing, and regions from a planning spreadsheet. Joins let you answer questions across those systems: Which plans create the most high-priority tickets? Which regions have unresolved billing issues? Which customer segment needs better onboarding?

This lesson uses synthetic support and invoice data. The examples keep report output aggregate so no individual customer is exposed unnecessarily.

## 📚 Concept Walkthrough

| Join Type | Plain Meaning | Analyst Use |
|---|---|---|
| Inner join | Keep only matching rows from both tables | Tickets that have valid customers |
| Left join | Keep all rows from the left table | Customers with or without tickets |
| Join key | The field used to match rows | `customer_id` |
| Cardinality | How many rows can match | One customer can have many tickets |
| Reconciliation | Checking expected counts | Find missing or duplicate matches |

A join can multiply rows. If one customer has three tickets and two invoices, a careless three-table join may create six combined rows for that customer. Aggregate carefully.

## 💻 Code Example

```python
from __future__ import annotations

import sqlite3


def setup_join_database(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            region TEXT NOT NULL,
            plan TEXT NOT NULL
        );

        CREATE TABLE tickets (
            ticket_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL
        );
        """
    )
    connection.executemany(
        "INSERT INTO customers (customer_id, region, plan) VALUES (?, ?, ?)",
        [
            (1, "North", "Starter"),
            (2, "South", "Pro"),
            (3, "West", "Pro"),
            (4, "East", "Enterprise"),
        ],
    )
    connection.executemany(
        """
        INSERT INTO tickets
            (ticket_id, customer_id, category, priority, status)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            (101, 1, "Billing", "High", "open"),
            (102, 1, "Login", "Low", "closed"),
            (103, 2, "Bug", "High", "open"),
            (104, 2, "Billing", "Medium", "open"),
            (105, 4, "Question", "Low", "closed"),
        ],
    )


def summarize_open_tickets_by_plan(connection: sqlite3.Connection) -> list[tuple[str, int, int]]:
    rows = connection.execute(
        """
        SELECT
            customers.plan,
            COUNT(tickets.ticket_id) AS open_ticket_count,
            COUNT(DISTINCT customers.customer_id) AS affected_customers
        FROM customers
        JOIN tickets
            ON customers.customer_id = tickets.customer_id
        WHERE tickets.status = ?
        GROUP BY customers.plan
        ORDER BY open_ticket_count DESC, customers.plan
        """,
        ("open",),
    ).fetchall()
    return [(str(plan), int(ticket_count), int(customer_count)) for plan, ticket_count, customer_count in rows]


def find_customers_without_tickets(connection: sqlite3.Connection) -> list[int]:
    rows = connection.execute(
        """
        SELECT customers.customer_id
        FROM customers
        LEFT JOIN tickets
            ON customers.customer_id = tickets.customer_id
        WHERE tickets.ticket_id IS NULL
        ORDER BY customers.customer_id
        """
    ).fetchall()
    return [int(row[0]) for row in rows]


if __name__ == "__main__":
    with sqlite3.connect(":memory:") as con:
        setup_join_database(con)
        print(summarize_open_tickets_by_plan(con))
        print(find_customers_without_tickets(con))
```

The first query uses an inner join because it only studies customers with open tickets. The second query uses a left join because it intentionally searches for customers with no matching tickets.

## 🧾 Join Review Checklist

| Check | Reason |
|---|---|
| Count rows before and after the join | Detect unexpected multiplication |
| Use stable keys | Avoid false matches from names |
| Choose join type intentionally | Missing matches can be signal or noise |
| Count distinct entities | Avoid duplicated customer counts |
| Keep raw records private | Reports usually need groups, not names |

## ⚠️ Common Mistakes

- Joining on names instead of IDs.
- Using an inner join when missing matches are important.
- Forgetting that one-to-many joins multiply rows.
- Counting rows when the business question asks for distinct customers.
- Mixing raw customer details into public analysis output.

## 💡 Reminder

Before reporting a joined metric, ask: "What row does this result represent now?"

## 🧼 Clean-Code Lens

- Keep join queries named after the business question they answer.
- Use table prefixes when column names could be ambiguous.
- Include `COUNT(DISTINCT ...)` when measuring entities after a one-to-many join.
- Add reconciliation queries for unmatched rows.
- Keep public reports at aggregate level unless raw records are explicitly required and authorized.

## 🧪 Practice Tasks

1. Add a query that counts open tickets by region.
2. Add a left-join query that lists customers with no open tickets.
3. Add a reconciliation query that finds tickets with missing customers.
4. Explain why `COUNT(*)` and `COUNT(DISTINCT customer_id)` can differ.
5. Rewrite the summary as privacy-aware report sentences.

## ✅ Knowledge Check

1. What does an inner join keep?
2. When is a left join useful?
3. Why can one-to-many joins multiply rows?
4. Why is `COUNT(DISTINCT ...)` useful after a join?
5. Why should raw joined records be handled carefully?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: matching rows, missing rows, multiplication, distinct entities, privacy
  WATCH: name-based joins, raw customer exposure
END

PRACTICE
BEGIN
  ADD: region group, no-open left join, orphan ticket check, count explanation, aggregate sentences
  KEEP: stable customer_id joins
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [SQLite SELECT documentation](https://www.sqlite.org/lang_select.html)
- [SQLite foreign key documentation](https://www.sqlite.org/foreignkeys.html)

## 🧭 Takeaways

- Joins combine related facts, but they can also duplicate or hide rows.
- Join type should match the business question.
- Professional joined reports include reconciliation and privacy boundaries.

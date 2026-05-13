# Database-Backed Analysis Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small SQLite-backed analysis project from setup to report.
- Insert related customer, ticket, and invoice-like rows safely.
- Query joined data with placeholders and aggregate reporting.
- Validate report behavior with `unittest`.
- Explain database-backed findings without exposing raw private records.

## 🧠 Layman Explanation

This capstone is the whole workflow in miniature. You create the filing cabinet, put clean records into the right drawers, ask careful questions, and write a short report that a manager could use.

The goal is not to build a giant system. The goal is to prove you can connect Python and SQL safely, keep data relationships straight, test your assumptions, and share only the information the report needs.

> Key mental model: a database-backed analysis is only as trustworthy as its schema, inputs, joins, and wording.

## 🌍 Why This Matters

A portfolio project becomes more credible when it shows database skill. Employers want analysts who can move beyond spreadsheets: create repeatable data structures, write safe queries, handle joins, validate outputs, and explain caveats. This capstone gives you a compact project that can later grow into a notebook, dashboard, scheduled report, or reproducible pipeline.

The scenario is a synthetic support operation. It avoids emails, phone numbers, payment details, and raw private notes. Public output stays aggregate.

## 📚 Concept Walkthrough

| Capstone Part | Purpose | Professional Habit |
|---|---|---|
| Schema | Define tables and rules | Make assumptions visible |
| Seed data | Insert realistic synthetic rows | Keep portfolio data public-safe |
| Parameterized query | Filter safely | Prevent unsafe SQL construction |
| Join and aggregate | Answer cross-table questions | Count entities carefully |
| Report lines | Explain results | Avoid raw private records |
| Tests | Protect behavior | Catch broken schema or query changes |

The capstone intentionally uses SQLite only. A later professional project can swap in another database, but the analysis habits stay the same.

## 💻 Code Example

```python
from __future__ import annotations

import sqlite3
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class PlanSupportSummary:
    plan: str
    active_customers: int
    open_tickets: int
    high_priority_tickets: int
    monthly_value: float


def create_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            region TEXT NOT NULL,
            plan TEXT NOT NULL,
            is_active INTEGER NOT NULL CHECK (is_active IN (0, 1))
        );

        CREATE TABLE tickets (
            ticket_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );

        CREATE TABLE invoices (
            invoice_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            amount REAL NOT NULL CHECK (amount >= 0),
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        );
        """
    )


def seed_synthetic_data(connection: sqlite3.Connection) -> None:
    connection.executemany(
        "INSERT INTO customers (customer_id, region, plan, is_active) VALUES (?, ?, ?, ?)",
        [
            (1, "North", "Starter", 1),
            (2, "South", "Pro", 1),
            (3, "West", "Pro", 1),
            (4, "East", "Enterprise", 1),
            (5, "North", "Starter", 0),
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
            (105, 3, "Question", "Low", "open"),
            (106, 4, "Bug", "High", "closed"),
        ],
    )
    connection.executemany(
        """
        INSERT INTO invoices
            (invoice_id, customer_id, month, amount)
        VALUES (?, ?, ?, ?)
        """,
        [
            (1001, 1, "2026-04", 49.0),
            (1002, 2, "2026-04", 129.0),
            (1003, 3, "2026-04", 129.0),
            (1004, 4, "2026-04", 399.0),
            (1005, 5, "2026-04", 49.0),
        ],
    )


def initialize_database(connection: sqlite3.Connection) -> None:
    connection.execute("PRAGMA foreign_keys = ON")
    create_schema(connection)
    seed_synthetic_data(connection)


def summarize_plan_support(
    connection: sqlite3.Connection,
    region: str | None = None,
) -> list[PlanSupportSummary]:
    where_clause = "WHERE customers.is_active = 1"
    parameters: list[object] = []
    if region is not None:
        if not region.strip():
            raise ValueError("Region filter cannot be blank.")
        where_clause += " AND customers.region = ?"
        parameters.append(region)

    rows = connection.execute(
        f"""
        WITH ticket_summary AS (
            SELECT
                customer_id,
                COUNT(CASE WHEN status = 'open' THEN ticket_id END) AS open_tickets,
                COUNT(CASE
                    WHEN status = 'open' AND priority = 'High' THEN ticket_id
                END) AS high_priority_tickets
            FROM tickets
            GROUP BY customer_id
        ),
        invoice_summary AS (
            SELECT
                customer_id,
                SUM(amount) AS monthly_value
            FROM invoices
            WHERE month = '2026-04'
            GROUP BY customer_id
        )
        SELECT
            customers.plan,
            COUNT(DISTINCT customers.customer_id) AS active_customers,
            COALESCE(SUM(ticket_summary.open_tickets), 0) AS open_tickets,
            COALESCE(SUM(ticket_summary.high_priority_tickets), 0) AS high_priority_tickets,
            COALESCE(SUM(invoice_summary.monthly_value), 0) AS monthly_value
        FROM customers
        LEFT JOIN ticket_summary
            ON customers.customer_id = ticket_summary.customer_id
        LEFT JOIN invoice_summary
            ON customers.customer_id = invoice_summary.customer_id
        {where_clause}
        GROUP BY customers.plan
        ORDER BY monthly_value DESC, customers.plan
        """,
        parameters,
    ).fetchall()

    return [
        PlanSupportSummary(
            plan=str(plan),
            active_customers=int(active_customers),
            open_tickets=int(open_tickets),
            high_priority_tickets=int(high_priority_tickets),
            monthly_value=round(float(monthly_value), 2),
        )
        for plan, active_customers, open_tickets, high_priority_tickets, monthly_value in rows
    ]


def build_public_report(summaries: list[PlanSupportSummary]) -> list[str]:
    if not summaries:
        return ["No active customer records matched the selected filters."]

    lines: list[str] = []
    for item in summaries:
        risk_note = " Review high-priority workload." if item.high_priority_tickets else ""
        lines.append(
            f"{item.plan}: {item.active_customers} active customer(s), "
            f"{item.open_tickets} open ticket(s), "
            f"${item.monthly_value:.2f} April value.{risk_note}"
        )
    return lines


class DatabaseBackedAnalysisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        initialize_database(self.connection)

    def tearDown(self) -> None:
        self.connection.close()

    def test_schema_has_expected_customer_count(self) -> None:
        row = self.connection.execute("SELECT COUNT(*) FROM customers").fetchone()
        self.assertEqual(row[0], 5)

    def test_summary_groups_active_customers_by_plan(self) -> None:
        summaries = summarize_plan_support(self.connection)
        by_plan = {summary.plan: summary for summary in summaries}

        self.assertEqual(by_plan["Pro"].active_customers, 2)
        self.assertEqual(by_plan["Pro"].open_tickets, 3)
        self.assertEqual(by_plan["Starter"].monthly_value, 49.0)

    def test_region_filter_uses_safe_value_boundary(self) -> None:
        summaries = summarize_plan_support(self.connection, region="North")

        self.assertEqual(len(summaries), 1)
        self.assertEqual(summaries[0].plan, "Starter")

    def test_blank_region_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            summarize_plan_support(self.connection, region="   ")

    def test_public_report_avoids_raw_identifiers(self) -> None:
        report = " ".join(build_public_report(summarize_plan_support(self.connection)))

        self.assertNotIn("customer_id", report.lower())
        self.assertNotIn("@", report)
        self.assertIn("active customer", report)


if __name__ == "__main__":
    unittest.main()
```

The query uses a small dynamic `WHERE` clause because the region filter is optional. The region value still uses a placeholder. If you later add dynamic columns or directions, use allowlists as shown earlier in the month.

## 🧾 Capstone Review Checklist

| Review Question | Why It Matters |
|---|---|
| Does the schema show the real relationships? | Prevents vague data modeling |
| Are inserts parameterized? | Protects value boundaries |
| Does the query pre-aggregate one-to-many tables? | Avoids join multiplication errors |
| Are filters validated? | Prevents misleading empty or broad reports |
| Does the public report avoid raw records? | Protects privacy and portfolio safety |
| Do tests cover both success and rejection paths? | Makes the project maintainable |

## ⚠️ Common Mistakes

- Building a report directly from raw CSV rows when a database structure would make checks easier.
- Joining invoices and tickets without pre-aggregating one-to-many tables.
- Adding optional filters through unsafe string concatenation.
- Treating a green report as correct without tests for counts and wording.
- Publishing customer-level rows in a portfolio screenshot.

## 💡 Reminder

A database-backed capstone should prove discipline: schema, safe inputs, joins, tests, and careful language.

## 🧼 Clean-Code Lens

- Keep schema creation, seeding, querying, reporting, and tests separate.
- Use synthetic data that resembles real work without copying real records.
- Use placeholders for filter values.
- Pre-aggregate one-to-many tables before combining support and invoice metrics.
- Keep public wording aggregate and caveated.

## 🧪 Practice Tasks

1. Add a `category` filter using a placeholder.
2. Add a warning when a plan has high-priority open tickets.
3. Add a reconciliation query for invoices with missing customers.
4. Export report lines to a Markdown file.
5. Add a test that verifies no inactive customer is counted.

## ✅ Knowledge Check

1. Why does the capstone use separate customer, ticket, and invoice tables?
2. Why does the query pre-aggregate ticket and invoice metrics before grouping by plan?
3. Why is the region filter validated before querying?
4. What privacy rule does the public report follow?
5. Why are tests valuable for a database-backed analysis?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: relationships, join multiplication, filter boundary, aggregate output, regression checks
  WATCH: raw identifiers, inactive customer counts
END

PRACTICE
BEGIN
  ADD: category parameter, high-priority warning, orphan invoice check, markdown export, inactive test
  KEEP: synthetic data and safe report wording
END
```

## 🔗 Resources

- [Python 3.14 `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [SQLite SELECT documentation](https://www.sqlite.org/lang_select.html)
- [SQLite foreign key documentation](https://www.sqlite.org/foreignkeys.html)

## 🧭 Takeaways

- Database-backed analysis combines data modeling, safe querying, joining, and reporting.
- Tests protect analysis code from quiet schema or query regressions.
- Aggregate public reports are safer and more professional than raw-record dumps.

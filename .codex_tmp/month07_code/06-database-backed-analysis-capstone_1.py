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
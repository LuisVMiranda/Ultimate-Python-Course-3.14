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
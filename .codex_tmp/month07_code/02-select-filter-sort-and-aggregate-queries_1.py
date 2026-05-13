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
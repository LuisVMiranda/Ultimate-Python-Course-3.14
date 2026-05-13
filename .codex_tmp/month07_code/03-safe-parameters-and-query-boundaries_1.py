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
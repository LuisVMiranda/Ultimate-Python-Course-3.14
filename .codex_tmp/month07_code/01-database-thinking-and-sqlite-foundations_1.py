from __future__ import annotations

import sqlite3
from pathlib import Path


def create_customer_database(database_path: Path) -> None:
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY,
                company_name TEXT NOT NULL,
                region TEXT NOT NULL,
                plan TEXT NOT NULL,
                monthly_value REAL NOT NULL CHECK (monthly_value >= 0)
            )
            """
        )
        connection.executemany(
            """
            INSERT OR REPLACE INTO customers
                (customer_id, company_name, region, plan, monthly_value)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Northwind Support", "North", "Starter", 49.0),
                (2, "Blue River Clinic", "South", "Pro", 129.0),
                (3, "Cedar Foods", "West", "Pro", 129.0),
                (4, "Atlas Logistics", "East", "Enterprise", 399.0),
            ],
        )


def list_customers_by_value(database_path: Path) -> list[tuple[str, str, float]]:
    with sqlite3.connect(database_path) as connection:
        rows = connection.execute(
            """
            SELECT company_name, plan, monthly_value
            FROM customers
            ORDER BY monthly_value DESC, company_name
            """
        ).fetchall()
    return [(str(name), str(plan), float(value)) for name, plan, value in rows]


if __name__ == "__main__":
    db_path = Path("support_accounts.db")
    create_customer_database(db_path)
    for company_name, plan, monthly_value in list_customers_by_value(db_path):
        print(f"{company_name}: {plan} at ${monthly_value:.2f}/month")
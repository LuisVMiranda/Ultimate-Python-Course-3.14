from __future__ import annotations

import csv
import sqlite3
from dataclasses import dataclass
from pathlib import Path


REQUIRED_HEADERS = {"customer_id", "company_name", "region", "plan", "monthly_value"}


@dataclass(frozen=True)
class ImportSummary:
    inserted_rows: int
    source_name: str
    table_name: str


def prepare_customer_table(connection: sqlite3.Connection) -> None:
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


def parse_customer_row(row: dict[str, str]) -> tuple[int, str, str, str, float]:
    customer_id = int(row["customer_id"])
    company_name = row["company_name"].strip()
    region = row["region"].strip()
    plan = row["plan"].strip()
    monthly_value = float(row["monthly_value"])

    if customer_id <= 0:
        raise ValueError("customer_id must be positive.")
    if not company_name or not region or not plan:
        raise ValueError("company_name, region, and plan are required.")
    if monthly_value < 0:
        raise ValueError("monthly_value cannot be negative.")

    return customer_id, company_name, region, plan, monthly_value


def import_customers_csv(database_path: Path, csv_path: Path) -> ImportSummary:
    with csv_path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError("CSV file is missing headers.")
        missing = REQUIRED_HEADERS.difference(reader.fieldnames)
        if missing:
            raise ValueError(f"CSV file is missing required headers: {sorted(missing)}")

        parsed_rows = [parse_customer_row(row) for row in reader]

    with sqlite3.connect(database_path) as connection:
        prepare_customer_table(connection)
        connection.executemany(
            """
            INSERT INTO customers
                (customer_id, company_name, region, plan, monthly_value)
            VALUES (?, ?, ?, ?, ?)
            """,
            parsed_rows,
        )

    return ImportSummary(
        inserted_rows=len(parsed_rows),
        source_name=csv_path.name,
        table_name="customers",
    )
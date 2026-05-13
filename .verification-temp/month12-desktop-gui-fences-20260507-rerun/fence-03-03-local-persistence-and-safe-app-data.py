from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sqlite3
import tempfile


@dataclass(frozen=True)
class ServiceCase:
    title: str
    priority: str
    status: str
    note: str = ""


class CaseRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def connect(self) -> sqlite3.Connection:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        connection = self.connect()
        try:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS service_cases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    status TEXT NOT NULL,
                    note TEXT NOT NULL
                )
                """
            )
            connection.commit()
        finally:
            connection.close()

    def add_case(self, case: ServiceCase) -> int:
        connection = self.connect()
        try:
            cursor = connection.execute(
                """
                INSERT INTO service_cases (title, priority, status, note)
                VALUES (?, ?, ?, ?)
                """,
                (case.title, case.priority, case.status, case.note),
            )
            connection.commit()
            return int(cursor.lastrowid)
        finally:
            connection.close()

    def list_cases(self) -> list[ServiceCase]:
        connection = self.connect()
        try:
            rows = connection.execute(
                """
                SELECT title, priority, status, note
                FROM service_cases
                ORDER BY id
                """
            ).fetchall()
        finally:
            connection.close()
        return [
            ServiceCase(
                title=row["title"],
                priority=row["priority"],
                status=row["status"],
                note=row["note"],
            )
            for row in rows
        ]

    def count_by_status(self) -> dict[str, int]:
        connection = self.connect()
        try:
            rows = connection.execute(
                """
                SELECT status, COUNT(*) AS total
                FROM service_cases
                GROUP BY status
                """
            ).fetchall()
        finally:
            connection.close()
        return {row["status"]: int(row["total"]) for row in rows}


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        repository = CaseRepository(Path(temporary) / "cases.db")
        repository.initialize()
        repository.add_case(ServiceCase("Printer offline", "High", "Open", "Fictional case"))
        repository.add_case(ServiceCase("Replace keyboard", "Low", "Resolved", "Fictional case"))
        print(repository.list_cases())
        print(repository.count_by_status())


if __name__ == "__main__":
    main()

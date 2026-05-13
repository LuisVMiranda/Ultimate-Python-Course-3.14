from __future__ import annotations

import sqlite3
from dataclasses import dataclass


SORT_COLUMNS = {"title": "title", "created": "created_at"}
SORT_DIRECTIONS = {"asc": "ASC", "desc": "DESC"}


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    title: str


def setup_database() -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    connection.execute("CREATE TABLE notes(note_id INTEGER, owner_id INTEGER, title TEXT, created_at TEXT)")
    connection.executemany(
        "INSERT INTO notes VALUES(?, ?, ?, ?)",
        [
            (1, 10, "incident checklist", "2026-05-01"),
            (2, 10, "release notes", "2026-05-02"),
            (3, 20, "private roadmap", "2026-05-03"),
        ],
    )
    return connection


def list_notes(connection: sqlite3.Connection, owner_id: int, sort_by: str, direction: str) -> list[Note]:
    column = SORT_COLUMNS.get(sort_by)
    order = SORT_DIRECTIONS.get(direction.lower())
    if column is None or order is None:
        raise ValueError("unsupported sort option")

    rows = connection.execute(
        f"SELECT note_id, owner_id, title FROM notes WHERE owner_id = ? ORDER BY {column} {order}",
        (owner_id,),
    ).fetchall()
    return [Note(note_id=row[0], owner_id=row[1], title=row[2]) for row in rows]


if __name__ == "__main__":
    db = setup_database()
    for note in list_notes(db, owner_id=10, sort_by="created", direction="desc"):
        print(f"{note.note_id}: {note.title}")


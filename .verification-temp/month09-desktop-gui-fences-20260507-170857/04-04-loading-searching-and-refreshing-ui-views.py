import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    status: str
    priority: int


def initialize(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            status TEXT NOT NULL CHECK (status IN ('open', 'done')),
            priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5)
        )
        """
    )


def add_task(connection: sqlite3.Connection, title: str, status: str, priority: int) -> None:
    connection.execute(
        "INSERT INTO tasks(title, status, priority) VALUES (?, ?, ?)",
        (title.strip(), status, priority),
    )
    connection.commit()


def search_tasks(connection: sqlite3.Connection, search_text: str, status: str | None = None) -> list[Task]:
    pattern = f"%{search_text.strip()}%"
    if status is None:
        rows = connection.execute(
            """
            SELECT id, title, status, priority
            FROM tasks
            WHERE title LIKE ?
            ORDER BY priority DESC, id
            """,
            (pattern,),
        ).fetchall()
    else:
        rows = connection.execute(
            """
            SELECT id, title, status, priority
            FROM tasks
            WHERE title LIKE ? AND status = ?
            ORDER BY priority DESC, id
            """,
            (pattern, status),
        ).fetchall()
    return [Task(*row) for row in rows]


def to_display_rows(tasks: list[Task]) -> list[tuple[str, str, str, str]]:
    return [(str(task.id), task.title, task.status, str(task.priority)) for task in tasks]


def main() -> None:
    with sqlite3.connect(":memory:") as connection:
        initialize(connection)
        add_task(connection, "Review invoice export", "open", 4)
        add_task(connection, "Archive done requests", "done", 2)
        rows = to_display_rows(search_tasks(connection, "review", "open"))
        for row in rows:
            print(" | ".join(row))


if __name__ == "__main__":
    main()

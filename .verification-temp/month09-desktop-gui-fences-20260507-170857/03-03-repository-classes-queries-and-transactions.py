import sqlite3
from dataclasses import dataclass


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    status TEXT NOT NULL CHECK (status IN ('open', 'done')),
    priority INTEGER NOT NULL CHECK (priority BETWEEN 1 AND 5)
);
"""


@dataclass(frozen=True)
class Task:
    id: int
    title: str
    status: str
    priority: int


class TaskRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.executescript(SCHEMA)

    def add_task(self, title: str, priority: int = 3) -> int:
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("title is required")
        if priority < 1 or priority > 5:
            raise ValueError("priority must be between 1 and 5")
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title, status, priority) VALUES (?, 'open', ?)",
                (cleaned_title, priority),
            )
        return int(cursor.lastrowid)

    def set_status(self, task_id: int, status: str) -> None:
        if status not in {"open", "done"}:
            raise ValueError("status must be open or done")
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET status = ? WHERE id = ?",
                (status, task_id),
            )
        if cursor.rowcount != 1:
            raise LookupError("task not found")

    def list_tasks(self, status: str | None = None) -> list[Task]:
        if status is None:
            rows = self.connection.execute(
                "SELECT id, title, status, priority FROM tasks ORDER BY priority DESC, id"
            ).fetchall()
        else:
            rows = self.connection.execute(
                "SELECT id, title, status, priority FROM tasks WHERE status = ? ORDER BY priority DESC, id",
                (status,),
            ).fetchall()
        return [Task(*row) for row in rows]


def main() -> None:
    with sqlite3.connect(":memory:") as connection:
        repository = TaskRepository(connection)
        task_id = repository.add_task("Review local backup workflow", priority=4)
        repository.set_status(task_id, "done")
        for task in repository.list_tasks():
            print(f"{task.id}: {task.title} [{task.status}]")


if __name__ == "__main__":
    main()

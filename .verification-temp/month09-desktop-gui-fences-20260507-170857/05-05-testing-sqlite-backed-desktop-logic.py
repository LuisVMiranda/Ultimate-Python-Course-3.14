import sqlite3
import unittest


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL CHECK (length(trim(title)) > 0),
    status TEXT NOT NULL CHECK (status IN ('open', 'done'))
);
"""


class TaskRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection
        self.connection.executescript(SCHEMA)

    def add_task(self, title: str) -> int:
        cleaned_title = title.strip()
        if not cleaned_title:
            raise ValueError("title is required")
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO tasks(title, status) VALUES (?, 'open')",
                (cleaned_title,),
            )
        return int(cursor.lastrowid)

    def mark_done(self, task_id: int) -> None:
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE tasks SET status = 'done' WHERE id = ?",
                (task_id,),
            )
        if cursor.rowcount != 1:
            raise LookupError("task not found")

    def titles_for_status(self, status: str) -> list[str]:
        if status not in {"open", "done"}:
            raise ValueError("unknown status")
        rows = self.connection.execute(
            "SELECT title FROM tasks WHERE status = ? ORDER BY id",
            (status,),
        ).fetchall()
        return [row[0] for row in rows]


class TaskRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.connection = sqlite3.connect(":memory:")
        self.repository = TaskRepository(self.connection)

    def tearDown(self) -> None:
        self.connection.close()

    def test_add_task_returns_id_and_lists_open_title(self) -> None:
        task_id = self.repository.add_task("Prepare desk audit")
        self.assertGreater(task_id, 0)
        self.assertEqual(self.repository.titles_for_status("open"), ["Prepare desk audit"])

    def test_blank_title_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.repository.add_task("   ")

    def test_mark_done_moves_task_out_of_open_list(self) -> None:
        task_id = self.repository.add_task("Archive old export")
        self.repository.mark_done(task_id)
        self.assertEqual(self.repository.titles_for_status("open"), [])
        self.assertEqual(self.repository.titles_for_status("done"), ["Archive old export"])

    def test_missing_task_raises_lookup_error(self) -> None:
        with self.assertRaises(LookupError):
            self.repository.mark_done(999)

    def test_search_text_that_looks_like_sql_stays_data(self) -> None:
        tricky_title = "Review input '); DROP TABLE tasks; --"
        self.repository.add_task(tricky_title)
        self.assertEqual(self.repository.titles_for_status("open"), [tricky_title])


if __name__ == "__main__":
    unittest.main(verbosity=2)

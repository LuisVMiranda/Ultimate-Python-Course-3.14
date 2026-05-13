import unittest
from dataclasses import dataclass
from queue import Empty, Queue
from threading import Event


@dataclass(frozen=True)
class TaskMessage:
    kind: str
    detail: str
    completed: int
    total: int


def normalize_task_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("Task name cannot be blank.")
    return cleaned.casefold().replace(" ", "-")


def build_progress_message(name: str, completed: int, total: int) -> TaskMessage:
    if completed < 0 or total < 0 or completed > total:
        raise ValueError("Invalid progress counts.")
    return TaskMessage("progress", normalize_task_name(name), completed, total)


def run_until_cancelled(names: list[str], cancel_event: Event, messages: Queue[TaskMessage]) -> None:
    total = len(names)
    completed = 0
    for name in names:
        if cancel_event.is_set():
            messages.put(TaskMessage("cancelled", "Cancel acknowledged.", completed, total))
            return
        completed += 1
        messages.put(build_progress_message(name, completed, total))
    messages.put(TaskMessage("done", "Complete.", completed, total))


def drain(messages: Queue[TaskMessage]) -> list[TaskMessage]:
    result: list[TaskMessage] = []
    while True:
        try:
            result.append(messages.get_nowait())
        except Empty:
            return result


class ResponsiveTaskTests(unittest.TestCase):
    def test_normalize_task_name(self) -> None:
        self.assertEqual(normalize_task_name(" Daily Report "), "daily-report")

    def test_blank_task_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            normalize_task_name("   ")

    def test_progress_counts_are_validated(self) -> None:
        with self.assertRaises(ValueError):
            build_progress_message("demo", completed=3, total=2)

    def test_batch_sends_done_message(self) -> None:
        messages: Queue[TaskMessage] = Queue()
        run_until_cancelled(["A", "B"], Event(), messages)
        drained = drain(messages)
        self.assertEqual(drained[-1].kind, "done")
        self.assertEqual(drained[-1].completed, 2)

    def test_batch_can_cancel_before_work(self) -> None:
        messages: Queue[TaskMessage] = Queue()
        cancel_event = Event()
        cancel_event.set()
        run_until_cancelled(["A", "B"], cancel_event, messages)
        drained = drain(messages)
        self.assertEqual(drained[0].kind, "cancelled")
        self.assertEqual(drained[0].completed, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
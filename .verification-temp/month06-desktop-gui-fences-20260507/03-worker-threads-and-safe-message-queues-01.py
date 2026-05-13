from dataclasses import dataclass
from queue import Empty, Queue
from threading import Thread
from time import sleep


@dataclass(frozen=True)
class TaskMessage:
    kind: str
    detail: str
    completed: int
    total: int


def clean_record(record: str) -> str:
    name = record.strip()
    if not name:
        raise ValueError("Record name cannot be blank.")
    return name.casefold().replace(" ", "-")


def worker(records: list[str], messages: Queue[TaskMessage]) -> None:
    total = len(records)
    completed = 0
    try:
        for record in records:
            cleaned = clean_record(record)
            completed += 1
            messages.put(TaskMessage("progress", cleaned, completed, total))
            sleep(0.01)
        messages.put(TaskMessage("done", "Batch complete.", completed, total))
    except Exception as exc:
        messages.put(TaskMessage("error", str(exc), completed, total))


def drain_messages(messages: Queue[TaskMessage]) -> list[TaskMessage]:
    drained: list[TaskMessage] = []
    while True:
        try:
            drained.append(messages.get_nowait())
        except Empty:
            return drained


def demo() -> None:
    messages: Queue[TaskMessage] = Queue()
    records = [" Quarterly Report ", " Inventory Snapshot ", " Support Queue "]
    thread = Thread(target=worker, args=(records, messages), daemon=False)
    thread.start()
    thread.join(timeout=2)

    for message in drain_messages(messages):
        print(f"{message.kind}: {message.detail} ({message.completed}/{message.total})")


if __name__ == "__main__":
    demo()
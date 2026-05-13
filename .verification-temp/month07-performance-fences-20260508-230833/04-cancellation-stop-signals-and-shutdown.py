from __future__ import annotations

from dataclasses import dataclass
from queue import Empty, Queue
from threading import Event, Thread
from time import sleep


@dataclass(frozen=True)
class AuditTask:
    task_id: str
    text: str


@dataclass(frozen=True)
class AuditResult:
    task_id: str
    status: str


def review_task(task: AuditTask) -> AuditResult:
    sleep(0.01)
    status = "needs-review" if "secret" in task.text.lower() else "ok"
    return AuditResult(task.task_id, status)


def worker(work_queue: Queue[AuditTask], stop_event: Event, results: list[AuditResult]) -> None:
    while not stop_event.is_set():
        try:
            task = work_queue.get(timeout=0.05)
        except Empty:
            continue
        try:
            results.append(review_task(task))
        finally:
            work_queue.task_done()


def run_with_time_budget(tasks: list[AuditTask], max_to_submit: int) -> list[AuditResult]:
    work_queue: Queue[AuditTask] = Queue()
    stop_event = Event()
    results: list[AuditResult] = []
    thread = Thread(target=worker, args=(work_queue, stop_event, results), name="audit-worker")
    thread.start()

    for task in tasks[:max_to_submit]:
        work_queue.put(task)
    work_queue.join()

    stop_event.set()
    thread.join(timeout=1)
    return sorted(results, key=lambda result: result.task_id)


if __name__ == "__main__":
    demo_tasks = [
        AuditTask("A-001", "Normal update"),
        AuditTask("A-002", "Mentions a placeholder secret"),
        AuditTask("A-003", "Routine note"),
    ]
    for result in run_with_time_budget(demo_tasks, max_to_submit=2):
        print(f"{result.task_id}: {result.status}")
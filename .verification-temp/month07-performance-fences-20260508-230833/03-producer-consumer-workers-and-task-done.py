from __future__ import annotations

from dataclasses import dataclass
from queue import Queue
from threading import Lock, Thread


@dataclass(frozen=True)
class NotificationJob:
    job_id: str
    recipient: str
    message: str


@dataclass(frozen=True)
class NotificationResult:
    job_id: str
    status: str
    detail: str


STOP = object()


class ResultLog:
    def __init__(self) -> None:
        self._lock = Lock()
        self._rows: list[NotificationResult] = []

    def add(self, result: NotificationResult) -> None:
        with self._lock:
            self._rows.append(result)

    def rows(self) -> list[NotificationResult]:
        with self._lock:
            return list(self._rows)


def handle_notification(job: NotificationJob) -> NotificationResult:
    if "@" not in job.recipient:
        return NotificationResult(job.job_id, "error", "recipient is not email-like")
    if not job.message.strip():
        return NotificationResult(job.job_id, "error", "message is empty")
    return NotificationResult(job.job_id, "ok", "queued for fake local delivery")


def worker(work_queue: Queue[NotificationJob | object], results: ResultLog) -> None:
    while True:
        item = work_queue.get()
        try:
            if item is STOP:
                return
            results.add(handle_notification(item))
        finally:
            work_queue.task_done()


def run_pipeline(jobs: list[NotificationJob], workers: int = 2) -> list[NotificationResult]:
    if workers < 1:
        raise ValueError("workers must be at least 1")

    work_queue: Queue[NotificationJob | object] = Queue()
    results = ResultLog()
    threads = [
        Thread(target=worker, args=(work_queue, results), name=f"notify-worker-{index}")
        for index in range(workers)
    ]
    for thread in threads:
        thread.start()
    for job in jobs:
        work_queue.put(job)
    for _ in threads:
        work_queue.put(STOP)

    work_queue.join()
    for thread in threads:
        thread.join(timeout=1)

    return sorted(results.rows(), key=lambda result: result.job_id)


if __name__ == "__main__":
    demo_jobs = [
        NotificationJob("N-001", "team@example.invalid", "Daily report is ready."),
        NotificationJob("N-002", "missing-address", "Please review the queue."),
        NotificationJob("N-003", "ops@example.invalid", ""),
    ]
    for row in run_pipeline(demo_jobs):
        print(f"{row.job_id}: {row.status} - {row.detail}")
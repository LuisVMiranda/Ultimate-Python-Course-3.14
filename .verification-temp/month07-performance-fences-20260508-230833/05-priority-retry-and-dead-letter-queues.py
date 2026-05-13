from __future__ import annotations

from dataclasses import dataclass, field
from queue import Empty, PriorityQueue
from typing import Literal


@dataclass(frozen=True)
class CleanupJob:
    job_id: str
    label: str
    fail_mode: Literal["never", "once", "always"] = "never"


@dataclass(order=True)
class PrioritizedJob:
    priority: int
    attempt: int
    job: CleanupJob = field(compare=False)


@dataclass(frozen=True)
class JobOutcome:
    job_id: str
    status: str
    attempts: int


def handle_job(item: PrioritizedJob) -> JobOutcome:
    job = item.job
    if job.fail_mode == "always":
        raise RuntimeError("fictional permanent failure")
    if job.fail_mode == "once" and item.attempt == 1:
        raise RuntimeError("fictional temporary failure")
    return JobOutcome(job.job_id, "ok", item.attempt)


def process_with_retries(jobs: list[PrioritizedJob], max_attempts: int = 2) -> tuple[list[JobOutcome], list[JobOutcome]]:
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    queue: PriorityQueue[PrioritizedJob] = PriorityQueue()
    for job in jobs:
        queue.put(job)

    completed: list[JobOutcome] = []
    dead_letters: list[JobOutcome] = []

    while True:
        try:
            item = queue.get_nowait()
        except Empty:
            break

        try:
            completed.append(handle_job(item))
        except RuntimeError:
            if item.attempt >= max_attempts:
                dead_letters.append(JobOutcome(item.job.job_id, "dead-letter", item.attempt))
            else:
                queue.put(PrioritizedJob(item.priority, item.attempt + 1, item.job))
        finally:
            queue.task_done()

    return completed, dead_letters


if __name__ == "__main__":
    demo_jobs = [
        PrioritizedJob(2, 1, CleanupJob("C-002", "routine report")),
        PrioritizedJob(1, 1, CleanupJob("C-001", "urgent account fix", "once")),
        PrioritizedJob(3, 1, CleanupJob("C-003", "bad fixture", "always")),
    ]
    done, failed = process_with_retries(demo_jobs)
    print(f"Completed: {done}")
    print(f"Needs review: {failed}")
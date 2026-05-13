from __future__ import annotations

from dataclasses import dataclass
from queue import Full, Queue


@dataclass(frozen=True)
class ReportJob:
    job_id: str
    rows: int


@dataclass(frozen=True)
class IntakeSummary:
    accepted: list[str]
    rejected: list[str]


def submit_jobs(jobs: list[ReportJob], capacity: int) -> IntakeSummary:
    if capacity < 1:
        raise ValueError("capacity must be at least 1")

    queue: Queue[ReportJob] = Queue(maxsize=capacity)
    accepted: list[str] = []
    rejected: list[str] = []

    for job in jobs:
        try:
            queue.put(job, block=False)
        except Full:
            rejected.append(job.job_id)
        else:
            accepted.append(job.job_id)

    return IntakeSummary(accepted=accepted, rejected=rejected)


def run_demo() -> IntakeSummary:
    jobs = [
        ReportJob("R-001", 120),
        ReportJob("R-002", 80),
        ReportJob("R-003", 450),
        ReportJob("R-004", 30),
    ]
    return submit_jobs(jobs, capacity=2)


if __name__ == "__main__":
    summary = run_demo()
    print(f"Accepted: {summary.accepted}")
    print(f"Rejected: {summary.rejected}")
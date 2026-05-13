from __future__ import annotations

from collections import Counter, defaultdict, deque
from dataclasses import dataclass


@dataclass(frozen=True)
class SupportJob:
    job_id: str
    owner: str
    status: str
    age_minutes: int


def normalize(value: str) -> str:
    cleaned = value.strip().lower()
    if not cleaned:
        raise ValueError("text fields must not be blank")
    return cleaned


def review_jobs(jobs: list[SupportJob]) -> dict[str, object]:
    if not jobs:
        raise ValueError("at least one job is required")

    status_counts: Counter[str] = Counter()
    jobs_by_owner: defaultdict[str, list[str]] = defaultdict(list)
    oldest_jobs: deque[str] = deque(maxlen=3)

    for job in sorted(jobs, key=lambda item: item.age_minutes):
        owner = normalize(job.owner)
        status = normalize(job.status)
        status_counts[status] += 1
        jobs_by_owner[owner].append(job.job_id)
        oldest_jobs.append(job.job_id)

    return {
        "status_counts": dict(status_counts),
        "jobs_by_owner": dict(jobs_by_owner),
        "oldest_job_ids": list(oldest_jobs),
    }


def main() -> None:
    jobs = [
        SupportJob("JOB-1", "Ari", "open", 15),
        SupportJob("JOB-2", "Ari", "waiting", 80),
        SupportJob("JOB-3", "Bea", "open", 120),
        SupportJob("JOB-4", "Cy", "resolved", 240),
    ]
    print(review_jobs(jobs))


if __name__ == "__main__":
    main()
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentJob:
    document_id: str
    page_count: int
    words_per_page: int


def estimate_review_cost(job: DocumentJob) -> tuple[str, int]:
    if job.page_count <= 0:
        raise ValueError(f"{job.document_id} has no pages")
    if job.words_per_page <= 0:
        raise ValueError(f"{job.document_id} has invalid word density")

    score = 0
    for page in range(job.page_count):
        score += (page + 1) * job.words_per_page
    return job.document_id, score


def build_jobs() -> list[DocumentJob]:
    return [
        DocumentJob("DOC-001", 8, 320),
        DocumentJob("DOC-002", 0, 280),
        DocumentJob("DOC-003", 5, 410),
    ]


def main() -> None:
    jobs = build_jobs()
    with ProcessPoolExecutor(max_workers=2) as executor:
        future_to_job = {
            executor.submit(estimate_review_cost, job): job for job in jobs
        }

        for future in as_completed(future_to_job):
            job = future_to_job[future]
            try:
                document_id, score = future.result(timeout=2)
            except ValueError as error:
                print(f"{job.document_id}: rejected: {error}")
            else:
                print(f"{document_id}: estimated cost score {score}")


if __name__ == "__main__":
    main()

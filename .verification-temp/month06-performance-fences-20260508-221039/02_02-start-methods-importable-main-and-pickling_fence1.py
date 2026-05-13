from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from multiprocessing import get_context


@dataclass(frozen=True)
class ReviewJob:
    invoice_id: str
    cents: int
    approval_steps: tuple[str, ...]


def review_invoice(job: ReviewJob) -> tuple[str, str]:
    if job.cents < 0:
        return job.invoice_id, "invalid amount"
    if job.cents >= 100_000 and "manager" not in job.approval_steps:
        return job.invoice_id, "needs manager approval"
    return job.invoice_id, "ready"


def build_jobs() -> list[ReviewJob]:
    return [
        ReviewJob("INV-100", 12_500, ("clerk",)),
        ReviewJob("INV-101", 250_000, ("clerk", "manager")),
        ReviewJob("INV-102", 140_000, ("clerk",)),
    ]


def main() -> None:
    context = get_context("spawn")
    with ProcessPoolExecutor(max_workers=2, mp_context=context) as executor:
        results = list(executor.map(review_invoice, build_jobs()))

    for invoice_id, status in sorted(results):
        print(f"{invoice_id}: {status}")


if __name__ == "__main__":
    main()

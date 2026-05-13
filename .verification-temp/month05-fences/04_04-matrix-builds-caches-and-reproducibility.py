from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class MatrixJob:
    os_name: str
    python_version: str
    command: str


def build_matrix(os_names: list[str], python_versions: list[str]) -> list[MatrixJob]:
    return [
        MatrixJob(os_name, python_version, "python -m unittest discover")
        for os_name, python_version in product(os_names, python_versions)
    ]


def review_matrix(jobs: list[MatrixJob], max_jobs: int = 4) -> list[str]:
    findings: list[str] = []
    if len(jobs) > max_jobs:
        findings.append(f"REVIEW: matrix has {len(jobs)} jobs; start smaller")
    if not any(job.python_version == "3.14" for job in jobs):
        findings.append("BLOCKER: Python 3.14 baseline is missing")
    if len({job.command for job in jobs}) != 1:
        findings.append("REVIEW: matrix jobs should share the same test command")
    return findings or ["OK: matrix is focused"]


if __name__ == "__main__":
    jobs = build_matrix(["ubuntu-latest", "windows-latest"], ["3.14"])
    for job in jobs:
        print(f"{job.os_name} / Python {job.python_version}: {job.command}")
    for finding in review_matrix(jobs):
        print(finding)
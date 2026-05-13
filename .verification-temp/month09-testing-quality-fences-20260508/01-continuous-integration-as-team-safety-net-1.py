from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    seconds: float
    public_message: str


def summarize_results(results: list[CheckResult]) -> list[str]:
    if not results:
        return ["NO CHECKS: configure at least one automated check"]

    summary: list[str] = []
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        summary.append(f"{status}: {result.name} ({result.seconds:.1f}s) - {result.public_message}")
    return summary


def overall_status(results: list[CheckResult]) -> str:
    if not results:
        return "failed"
    if all(result.passed for result in results):
        return "passed"
    return "failed"


checks = [
    CheckResult("compile", True, 0.4, "Python files parsed"),
    CheckResult("tests", False, 2.1, "2 failing tests in ticket validation"),
]

for line in summarize_results(checks):
    print(line)
print(f"overall={overall_status(checks)}")
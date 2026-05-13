from dataclasses import dataclass


@dataclass(frozen=True)
class GateFailure:
    gate: str
    exit_code: int
    log_excerpt: str
    same_commit_failed_before: bool


def classify_failure(failure: GateFailure) -> str:
    log = failure.log_excerpt.lower()
    if "permission" in log or "secret" in log:
        return "security-review"
    if "timed out" in log or failure.exit_code == 124:
        return "timeout-or-environment"
    if failure.same_commit_failed_before and ("random" in log or "order" in log):
        return "possible-flaky-test"
    if failure.exit_code != 0:
        return "probable-regression"
    return "needs-human-review"


def triage_summary(failure: GateFailure) -> str:
    category = classify_failure(failure)
    return f"{failure.gate}: {category}; inspect command logs and changed files next"


if __name__ == "__main__":
    failure = GateFailure(
        gate="unit-tests",
        exit_code=1,
        log_excerpt="AssertionError: expected sorted order",
        same_commit_failed_before=True,
    )
    print(triage_summary(failure))
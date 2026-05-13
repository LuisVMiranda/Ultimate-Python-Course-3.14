from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TestIssue:
    test_name: str
    failure_rate: float
    average_seconds: float
    protects_critical_behavior: bool
    has_owner: bool


def recommend_action(issue: TestIssue) -> str:
    if issue.failure_rate < 0 or issue.failure_rate > 1:
        raise ValueError("failure_rate must be between 0 and 1")
    if issue.average_seconds < 0:
        raise ValueError("average_seconds cannot be negative")

    if issue.failure_rate > 0.05 and issue.protects_critical_behavior:
        return "repair immediately"
    if issue.failure_rate > 0.05:
        return "quarantine with owner and deadline"
    if issue.average_seconds > 20 and not issue.protects_critical_behavior:
        return "move out of default feedback loop"
    if not issue.has_owner:
        return "assign owner or remove if obsolete"
    return "keep monitoring"


def maintenance_board(issues: list[TestIssue]) -> list[str]:
    return [f"{issue.test_name}: {recommend_action(issue)}" for issue in issues]


def demo() -> None:
    issues = [
        TestIssue("test_payment_total_rounding", 0.08, 0.2, True, True),
        TestIssue("test_export_visual_snapshot", 0.12, 32.0, False, False),
        TestIssue("test_title_normalization", 0.0, 0.1, False, True),
    ]
    for line in maintenance_board(issues):
        print(line)


if __name__ == "__main__":
    demo()
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class TestScope(StrEnum):
    UNIT = "unit"
    INTEGRATION = "integration"
    CONTRACT = "contract"
    END_TO_END = "end-to-end"


@dataclass(frozen=True)
class PlannedTest:
    name: str
    scope: TestScope
    protects_critical_flow: bool


def count_by_scope(planned_tests: list[PlannedTest]) -> dict[TestScope, int]:
    totals = {scope: 0 for scope in TestScope}
    for planned_test in planned_tests:
        totals[planned_test.scope] += 1
    return totals


def find_missing_critical_workflow(planned_tests: list[PlannedTest]) -> bool:
    return not any(
        test.scope == TestScope.END_TO_END and test.protects_critical_flow
        for test in planned_tests
    )


def summarize_strategy(planned_tests: list[PlannedTest]) -> list[str]:
    totals = count_by_scope(planned_tests)
    lines = [f"{scope.value}: {count}" for scope, count in totals.items()]

    if find_missing_critical_workflow(planned_tests):
        lines.append("warning: no end-to-end test protects a critical flow")
    if totals[TestScope.UNIT] == 0:
        lines.append("warning: no unit tests for fast diagnosis")
    return lines


def demo() -> None:
    planned_tests = [
        PlannedTest("normalize ticket title", TestScope.UNIT, False),
        PlannedTest("save ticket in repository", TestScope.INTEGRATION, True),
        PlannedTest("ticket API response shape", TestScope.CONTRACT, True),
        PlannedTest("customer submits urgent ticket", TestScope.END_TO_END, True),
    ]

    for line in summarize_strategy(planned_tests):
        print(line)


if __name__ == "__main__":
    demo()
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import PurePosixPath


@dataclass(frozen=True)
class MatrixEntry:
    os_name: str
    python_version: str


@dataclass(frozen=True)
class CheckStep:
    name: str
    command: tuple[str, ...]


@dataclass(frozen=True)
class PipelinePlan:
    name: str
    events: tuple[str, ...]
    permissions: dict[str, str]
    matrix: tuple[MatrixEntry, ...]
    checks: tuple[CheckStep, ...]
    artifacts: tuple[str, ...]


SAFE_ARTIFACT_ROOTS = {"reports", "coverage", "test-results"}
SAFE_ARTIFACT_SUFFIXES = {".txt", ".xml", ".json", ".html"}
EXPECTED_CHECK_ORDER = ("show-python-version", "install-dependencies", "compile", "lint", "test")


def artifact_path_is_safe(path_text: str) -> bool:
    path = PurePosixPath(path_text)
    if path.is_absolute() or ".." in path.parts:
        return False
    if len(path.parts) < 2:
        return False
    if path.parts[0] not in SAFE_ARTIFACT_ROOTS:
        return False
    return path.suffix in SAFE_ARTIFACT_SUFFIXES


def check_names_are_ordered(checks: tuple[CheckStep, ...]) -> bool:
    expected_positions = {name: index for index, name in enumerate(EXPECTED_CHECK_ORDER)}
    seen_positions: list[int] = []
    for check in checks:
        if check.name not in expected_positions:
            return False
        seen_positions.append(expected_positions[check.name])
    return seen_positions == sorted(seen_positions)


def validate_pipeline(plan: PipelinePlan) -> list[str]:
    issues: list[str] = []

    if not plan.name.strip():
        issues.append("workflow needs a clear name")
    if "pull_request" not in plan.events:
        issues.append("workflow should run on pull_request")
    if plan.permissions != {"contents": "read"}:
        issues.append("test workflow should use contents: read permission")
    if not plan.matrix:
        issues.append("workflow needs at least one matrix entry")
    if not any(entry.python_version == "3.14" for entry in plan.matrix):
        issues.append("workflow should include the Python 3.14 baseline")
    if not plan.checks:
        issues.append("workflow needs check steps")
    elif not check_names_are_ordered(plan.checks):
        issues.append("checks should follow setup, compile, lint, test order")

    for check in plan.checks:
        if not check.command:
            issues.append(f"{check.name} command cannot be empty")
        elif check.command[0] not in {"python", "ruff"}:
            issues.append(f"{check.name} command should start with an expected tool")

    for artifact in plan.artifacts:
        if not artifact_path_is_safe(artifact):
            issues.append(f"unsafe artifact path: {artifact}")

    return issues


def format_report(plan: PipelinePlan) -> list[str]:
    issues = validate_pipeline(plan)
    if not issues:
        matrix_text = ", ".join(f"{entry.os_name}/py{entry.python_version}" for entry in plan.matrix)
        return [f"PASS: {plan.name} is ready for review ({matrix_text})"]
    return [f"FAIL: {issue}" for issue in issues]


def demo_plan() -> PipelinePlan:
    return PipelinePlan(
        name="Python checks",
        events=("pull_request", "push"),
        permissions={"contents": "read"},
        matrix=(MatrixEntry("ubuntu-latest", "3.14"), MatrixEntry("windows-latest", "3.14")),
        checks=(
            CheckStep("show-python-version", ("python", "-c", "import sys; print(sys.version)")),
            CheckStep("install-dependencies", ("python", "-m", "pip", "install", "-r", "requirements.txt")),
            CheckStep("compile", ("python", "-m", "compileall", "src", "tests")),
            CheckStep("lint", ("ruff", "check", ".")),
            CheckStep("test", ("python", "-m", "pytest")),
        ),
        artifacts=("reports/pytest-summary.txt", "coverage/coverage.xml"),
    )


def run_demo() -> int:
    for line in format_report(demo_plan()):
        print(line)
    return 0


def test_demo_plan_passes() -> None:
    assert validate_pipeline(demo_plan()) == []


def test_pull_request_trigger_is_required() -> None:
    plan = PipelinePlan(
        name="Python checks",
        events=("push",),
        permissions={"contents": "read"},
        matrix=(MatrixEntry("ubuntu-latest", "3.14"),),
        checks=demo_plan().checks,
        artifacts=("reports/pytest-summary.txt",),
    )

    assert "workflow should run on pull_request" in validate_pipeline(plan)


def test_python_314_baseline_is_required() -> None:
    plan = PipelinePlan(
        name="Python checks",
        events=("pull_request",),
        permissions={"contents": "read"},
        matrix=(MatrixEntry("ubuntu-latest", "3.13"),),
        checks=demo_plan().checks,
        artifacts=("reports/pytest-summary.txt",),
    )

    assert "workflow should include the Python 3.14 baseline" in validate_pipeline(plan)


def test_broad_permissions_are_rejected() -> None:
    plan = PipelinePlan(
        name="Python checks",
        events=("pull_request",),
        permissions={"contents": "write"},
        matrix=(MatrixEntry("ubuntu-latest", "3.14"),),
        checks=demo_plan().checks,
        artifacts=("reports/pytest-summary.txt",),
    )

    assert "test workflow should use contents: read permission" in validate_pipeline(plan)


def test_check_order_is_reviewed() -> None:
    checks = (
        CheckStep("test", ("python", "-m", "pytest")),
        CheckStep("compile", ("python", "-m", "compileall", "src")),
    )
    plan = PipelinePlan(
        name="Python checks",
        events=("pull_request",),
        permissions={"contents": "read"},
        matrix=(MatrixEntry("ubuntu-latest", "3.14"),),
        checks=checks,
        artifacts=("reports/pytest-summary.txt",),
    )

    assert "checks should follow setup, compile, lint, test order" in validate_pipeline(plan)


def test_unsafe_artifact_paths_are_rejected() -> None:
    plan = PipelinePlan(
        name="Python checks",
        events=("pull_request",),
        permissions={"contents": "read"},
        matrix=(MatrixEntry("ubuntu-latest", "3.14"),),
        checks=demo_plan().checks,
        artifacts=("../private/customer-data.csv",),
    )

    assert "unsafe artifact path: ../private/customer-data.csv" in validate_pipeline(plan)


def test_report_is_public_and_project_relative() -> None:
    report = "\n".join(format_report(demo_plan()))

    assert "PASS: Python checks is ready for review" in report
    assert "C:\\" not in report
    assert "/home/" not in report
    assert "token" not in report.lower()


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Automated check pipeline capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
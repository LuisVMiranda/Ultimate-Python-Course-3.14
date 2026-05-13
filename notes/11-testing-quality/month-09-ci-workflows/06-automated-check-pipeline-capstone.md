# Automated Check Pipeline Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small CI pipeline for a Python project.
- Validate trigger, permission, matrix, check-order, and artifact decisions.
- Keep pipeline reports local, deterministic, and privacy-aware.
- Run the capstone in demo mode or explicit test mode.

## 🧠 Layman Explanation

This capstone is a rehearsal for CI. Instead of pushing a workflow to a live service, you will build a local planner that checks whether a fictional workflow makes professional sense.

The planner asks practical questions: Does it run on pull requests? Does it use narrow permissions? Does it test Python 3.14? Are checks ordered clearly? Are uploaded artifacts safe?

> Key mental model: before a team trusts automation, the automation design itself deserves review.

## 🌍 Why This Matters

Teams often copy a workflow file and hope it works. That can create hidden problems: missing pull-request checks, broad token permissions, unpinned assumptions, unsafe artifacts, or logs that make failures harder to debug.

This capstone keeps everything local and fictional. It does not call GitHub, install packages, upload artifacts, read secrets, or run shell commands. It teaches the review logic behind a safe beginner CI workflow.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `PipelinePlan` | Holds workflow intent | Review design before remote execution |
| `CheckStep` | Names an ordered check | Make failure points clear |
| `MatrixEntry` | Describes runner and Python version | Match CI to support targets |
| `validate_pipeline()` | Finds design issues | Catch risky automation choices early |
| `format_report()` | Produces public output | Keep reports actionable and privacy-safe |
| `--test` mode | Runs capstone verification | Separate demo behavior from tests |

## 💻 Complete Capstone

Save this as `automated_check_pipeline_capstone.py`. Run the demo with `python automated_check_pipeline_capstone.py`. Run tests with `python automated_check_pipeline_capstone.py --test`.

```python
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
```

## ⚠️ Common Mistakes

- Copying CI YAML without reviewing triggers and permissions.
- Running tests before dependencies are installed.
- Uploading private raw fixture files as artifacts.
- Expanding the matrix before the basic pipeline is reliable.
- Treating a green workflow as proof that the product has no risk.

## 💡 Reminder

A CI workflow is production code for your team's process. Review it with the same care as application code.

## 🧼 Clean-Code Lens

- Model workflow decisions as data before turning them into YAML.
- Keep validation functions small and focused.
- Use project-relative artifact paths.
- Keep reports public, deterministic, and sorted when order matters.
- Test risky automation assumptions directly.

## 🧪 Practice Tasks

1. Add `macos-latest` to the demo matrix.
2. Add a check that rejects empty artifact lists.
3. Add a safe artifact named `test-results/junit.xml`.
4. Add a failing command that starts with an unexpected tool and inspect the report.
5. Write the equivalent GitHub Actions YAML for the passing demo plan.

## ✅ Knowledge Check

1. Why does the capstone require `pull_request`?
2. Why does it require Python `3.14`?
3. Why are broad permissions rejected?
4. Why does check order matter?
5. Why are artifact paths validated?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: review before merge, shared feedback, branch safety
END

CHECK 2
BEGIN
  KEYWORDS: course baseline, supported runtime, version-specific behavior
END

CHECK 3
BEGIN
  KEYWORDS: least privilege, token scope, reduce damage
END

CHECK 4
BEGIN
  KEYWORDS: install first, cheap failures, readable logs
END

CHECK 5
BEGIN
  KEYWORDS: privacy, project-relative, report files only
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib Pure paths](https://docs.python.org/3.14/library/pathlib.html#pure-paths)
- [GitHub Actions documentation: workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitHub Actions documentation: building and testing Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
- [actions/setup-python official README](https://github.com/actions/setup-python)

## 🧭 Takeaways

- CI design can be reviewed before a workflow runs remotely.
- A useful beginner pipeline checks triggers, permissions, runtime, command order, and artifacts.
- Local capstones can teach remote workflow thinking safely.
- Green CI is evidence, not a guarantee.

from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectFile:
    path: str
    source: str


@dataclass(frozen=True)
class QualityIssue:
    path: str
    line: int
    rule: str
    message: str


def check_syntax(project_file: ProjectFile) -> list[QualityIssue]:
    try:
        ast.parse(project_file.source)
    except SyntaxError as error:
        return [
            QualityIssue(
                path=project_file.path,
                line=error.lineno or 1,
                rule="SYN001",
                message="Python cannot parse this file",
            )
        ]
    return []


def check_formatting(project_file: ProjectFile, max_line_length: int = 88) -> list[QualityIssue]:
    issues: list[QualityIssue] = []
    source = project_file.source
    lines = source.splitlines(keepends=True)

    if source and not source.endswith("\n"):
        issues.append(
            QualityIssue(project_file.path, len(lines), "FMT001", "file should end with newline")
        )

    for index, line in enumerate(lines, start=1):
        without_newline = line.rstrip("\n")
        if without_newline.rstrip(" \t") != without_newline:
            issues.append(QualityIssue(project_file.path, index, "FMT002", "trailing whitespace"))
        if len(without_newline) > max_line_length:
            issues.append(QualityIssue(project_file.path, index, "FMT003", "line is too long"))

    return issues


def check_lint_patterns(project_file: ProjectFile) -> list[QualityIssue]:
    syntax_issues = check_syntax(project_file)
    if syntax_issues:
        return []

    tree = ast.parse(project_file.source)
    issues: list[QualityIssue] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append(
                QualityIssue(project_file.path, node.lineno, "LNT001", "bare except hides failures")
            )

        if isinstance(node, ast.FunctionDef):
            for default in node.args.defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    issues.append(
                        QualityIssue(
                            project_file.path,
                            node.lineno,
                            "LNT002",
                            "mutable default argument can share state",
                        )
                    )

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "print":
                issues.append(
                    QualityIssue(project_file.path, node.lineno, "LNT003", "debug print in library code")
                )

    return issues


def run_quality_gate(files: list[ProjectFile]) -> list[QualityIssue]:
    issues: list[QualityIssue] = []
    for project_file in files:
        issues.extend(check_syntax(project_file))
        issues.extend(check_formatting(project_file))
        issues.extend(check_lint_patterns(project_file))
    return sorted(issues, key=lambda issue: (issue.path, issue.line, issue.rule))


def format_report(issues: list[QualityIssue]) -> list[str]:
    if not issues:
        return ["PASS: quality gate found no issues"]
    return [
        f"FAIL: {issue.path}:{issue.line}: {issue.rule}: {issue.message}"
        for issue in issues
    ]


def demo_files() -> list[ProjectFile]:
    return [
        ProjectFile(
            "support/status.py",
            "def normalize_status(raw, seen=[]):\n"
            "    try:\n"
            "        seen.append(raw.strip().lower())   \n"
            "    except:\n"
            "        print('bad status')\n"
            "    return seen",
        ),
        ProjectFile(
            "support/report.py",
            "def public_title(ticket):\n"
            "    return ticket['title'].strip()\n",
        ),
    ]


def run_demo() -> int:
    for line in format_report(run_quality_gate(demo_files())):
        print(line)
    return 1


def test_clean_file_passes_gate() -> None:
    files = [
        ProjectFile(
            "support/report.py",
            "def public_title(ticket):\n"
            "    return ticket['title'].strip()\n",
        )
    ]

    assert run_quality_gate(files) == []


def test_syntax_error_is_reported_without_lint_crash() -> None:
    files = [ProjectFile("support/broken.py", "def broken(value)\n    return value\n")]

    report = format_report(run_quality_gate(files))

    assert report == ["FAIL: support/broken.py:1: SYN001: Python cannot parse this file"]


def test_formatting_issues_are_reported() -> None:
    files = [ProjectFile("support/style.py", "value = 'needs newline'")]

    report = format_report(run_quality_gate(files))

    assert report == ["FAIL: support/style.py:1: FMT001: file should end with newline"]


def test_lint_patterns_are_reported_in_stable_order() -> None:
    files = [
        ProjectFile(
            "support/status.py",
            "def collect(raw, seen=[]):\n"
            "    try:\n"
            "        seen.append(raw)\n"
            "    except:\n"
            "        print('hidden')\n"
            "    return seen\n",
        )
    ]

    report = format_report(run_quality_gate(files))

    assert report == [
        "FAIL: support/status.py:1: LNT002: mutable default argument can share state",
        "FAIL: support/status.py:4: LNT001: bare except hides failures",
        "FAIL: support/status.py:5: LNT003: debug print in library code",
    ]


def test_report_uses_project_relative_paths_only() -> None:
    files = [ProjectFile("support/private.py", "print('debug')\n")]

    report = "\n".join(format_report(run_quality_gate(files)))

    assert "support/private.py" in report
    assert "C:\\" not in report
    assert "/home/" not in report


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Quality gate setup capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())

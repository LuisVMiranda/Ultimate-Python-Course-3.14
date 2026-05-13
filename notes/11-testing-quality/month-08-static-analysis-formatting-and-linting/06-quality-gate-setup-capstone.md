# Quality Gate Setup Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small local quality gate for Python files.
- Combine syntax, formatting, and lint-style checks.
- Keep reports deterministic and privacy-aware.
- Run the capstone in demo mode or explicit test mode.

## 🧠 Layman Explanation

This capstone is a checkpoint desk for a tiny codebase. Every file walks through the same stations: can Python read it, does it have obvious formatting drift, and does it contain a few risky beginner patterns?

The gate does not know everything. It simply catches common problems before a human reviewer spends time on the change.

> Key mental model: a quality gate turns team expectations into a repeatable local check.

## 🌍 Why This Matters

Professional projects use quality gates in local scripts, pre-commit hooks, pull requests, and CI pipelines. The best gates are fast, deterministic, and clear. They do not hide failures, leak private data, or depend on a developer's personal folders.

This capstone uses fictional files created inside a temporary project. It does not scan your real machine, call a network, execute untrusted project code, or require secrets.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `ProjectFile` | Holds relative file path and source text | Reports stable project-relative paths |
| `check_syntax()` | Parses Python source | Catch basic breakage first |
| `check_formatting()` | Flags final newline, trailing whitespace, long lines | Reduce review noise |
| `check_lint_patterns()` | Flags bare `except`, mutable defaults, and debug prints | Surface common risks |
| `run_quality_gate()` | Combines checks and sorts output | Make failures deterministic |
| `--test` mode | Runs capstone verification | Keep demo and tests separate |

The capstone intentionally models a small local gate. Real projects should use maintained tools such as Ruff and pytest once learners understand the purpose of each step.

## 💻 Complete Capstone

Save this as `quality_gate_capstone.py`. Run the demo with `python quality_gate_capstone.py`. Run tests with `python quality_gate_capstone.py --test`.

```python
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
```

The demo exits with `1` because it intentionally finds issues. In real quality-gate scripts, a nonzero exit code tells CI or a pre-commit hook to stop until the developer fixes the report.

## ⚠️ Common Mistakes

- Building a gate that scans real user folders instead of project files.
- Reporting absolute paths that expose private machine structure.
- Letting one syntax error crash every later check.
- Mixing formatting, linting, and behavior tests without a clear summary.
- Replacing mature tools with a homegrown checker in production.

## 💡 Reminder

A useful gate is deterministic, local, and specific about the next fix.

## 🧼 Clean-Code Lens

- Keep checks independent so one failure does not hide every other result.
- Use project-relative paths in reports.
- Sort findings for stable review output.
- Keep demo mode separate from test mode.
- Treat custom checks as teaching tools unless the team has a strong reason to maintain them.

## 🧪 Practice Tasks

1. Add a rule that flags `TODO` comments in release-bound files.
2. Add a `ProjectFile` with both a long line and a debug print.
3. Change `run_demo()` to return `0` when no issues are found.
4. Add a test for trailing whitespace.
5. Write a short README section explaining how a teammate should run the gate.

## ✅ Knowledge Check

1. Why does the capstone check syntax before lint patterns?
2. Why are reports sorted?
3. Why does the report avoid absolute paths?
4. Why does demo mode return a nonzero exit code when issues are found?
5. Why should real projects use maintained tools after learning the concept?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: parse first, avoid ast crash, clearer failure
END

CHECK 2
BEGIN
  KEYWORDS: deterministic output, review, CI comparisons
END

CHECK 3
BEGIN
  KEYWORDS: privacy, portability, stable project-relative output
END

CHECK 4
BEGIN
  KEYWORDS: gate failed, automation signal, stop before merge
END

CHECK 5
BEGIN
  KEYWORDS: tested rules, configuration, ecosystem maintenance
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: ast](https://docs.python.org/3.14/library/ast.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Ruff official documentation: the Ruff linter](https://docs.astral.sh/ruff/linter/)
- [Ruff official documentation: the Ruff Formatter](https://docs.astral.sh/ruff/formatter/)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Quality gates combine small checks into a repeatable workflow.
- Syntax, formatting, linting, and tests answer different questions.
- Privacy-aware reports use stable project-relative paths.
- Capstones can model real workflows without scanning real systems.

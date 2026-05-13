from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class LintIssue:
    rule: str
    line: int
    message: str


def lint_source(source: str) -> list[LintIssue]:
    tree = ast.parse(source)
    issues: list[LintIssue] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append(LintIssue("LOCAL001", node.lineno, "bare except hides failures"))

        if isinstance(node, ast.FunctionDef):
            for default in node.args.defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    issues.append(
                        LintIssue(
                            "LOCAL002",
                            node.lineno,
                            "mutable default argument can share state",
                        )
                    )

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "print":
                issues.append(LintIssue("LOCAL003", node.lineno, "debug print in library code"))

    return sorted(issues, key=lambda issue: (issue.line, issue.rule))


def format_lint_report(filename: str, issues: list[LintIssue]) -> list[str]:
    if not issues:
        return [f"PASS: {filename}"]
    return [
        f"FAIL: {filename}:{issue.line}: {issue.rule}: {issue.message}"
        for issue in issues
    ]


def main() -> None:
    sample = """
def collect_status(raw_status, seen=[]):
    try:
        seen.append(raw_status.strip().lower())
    except:
        print("bad status")
    return seen
"""
    for line in format_lint_report("status_tools.py", lint_source(sample)):
        print(line)


if __name__ == "__main__":
    main()

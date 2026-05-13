from __future__ import annotations

import ast
from dataclasses import dataclass


@dataclass(frozen=True)
class StaticIssue:
    line: int
    message: str


def find_bare_except_blocks(source: str) -> list[StaticIssue]:
    tree = ast.parse(source)
    issues: list[StaticIssue] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            issues.append(
                StaticIssue(
                    line=node.lineno,
                    message="Use a specific exception instead of bare except.",
                )
            )

    return issues


def build_report(source: str) -> list[str]:
    issues = find_bare_except_blocks(source)
    if not issues:
        return ["PASS: no bare except blocks found"]
    return [f"line {issue.line}: {issue.message}" for issue in issues]


def main() -> None:
    sample_code = """
def parse_status(raw):
    try:
        return raw.strip().lower()
    except:
        return "unknown"
"""
    for line in build_report(sample_code):
        print(line)


if __name__ == "__main__":
    main()

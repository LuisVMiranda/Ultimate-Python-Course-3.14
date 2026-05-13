from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FormattingIssue:
    line: int
    message: str


def find_formatting_drift(source: str, max_line_length: int = 88) -> list[FormattingIssue]:
    issues: list[FormattingIssue] = []
    lines = source.splitlines(keepends=True)

    if source and not source.endswith("\n"):
        issues.append(FormattingIssue(line=len(lines), message="file should end with newline"))

    for index, line in enumerate(lines, start=1):
        without_newline = line.rstrip("\n")
        if without_newline.rstrip(" \t") != without_newline:
            issues.append(FormattingIssue(line=index, message="trailing whitespace"))
        if len(without_newline) > max_line_length:
            issues.append(FormattingIssue(line=index, message="line is too long"))

    return issues


def check_source(name: str, source: str) -> list[str]:
    issues = find_formatting_drift(source)
    if not issues:
        return [f"PASS: {name}"]
    return [f"FAIL: {name}:{issue.line}: {issue.message}" for issue in issues]


def main() -> None:
    sample = "def send_report(customer_name):    \n    return 'Hello, ' + customer_name"
    for line in check_source("support_report.py", sample):
        print(line)


if __name__ == "__main__":
    main()

from __future__ import annotations

from dataclasses import dataclass


SENSITIVE_WORDS = ("token", "password", "secret", "api_key", "c:\\", "/home/")


@dataclass(frozen=True)
class CheckResult:
    name: str
    passed: bool
    command: str
    note: str


def is_public_safe(text: str) -> bool:
    lowered = text.lower()
    return not any(word in lowered for word in SENSITIVE_WORDS)


def build_review_note(results: list[CheckResult]) -> str:
    if not results:
        raise ValueError("at least one check result is required")

    lines = ["Quality Review Note", "==================="]
    for result in results:
        combined = f"{result.name} {result.command} {result.note}"
        if not is_public_safe(combined):
            raise ValueError(f"{result.name} includes sensitive review text")
        status = "PASS" if result.passed else "FAIL"
        lines.append(f"- {status}: {result.name} using `{result.command}`")
        lines.append(f"  Note: {result.note}")

    passed_count = sum(1 for result in results if result.passed)
    lines.append(f"Summary: {passed_count} of {len(results)} checks passed.")
    lines.append("Limit: passing checks support confidence but do not replace human review.")
    return "\n".join(lines)


if __name__ == "__main__":
    results = [
        CheckResult("compile", True, "python -m compileall src", "source files parse"),
        CheckResult("tests", True, "python -m pytest tests", "behavior checks passed"),
    ]
    print(build_review_note(results))
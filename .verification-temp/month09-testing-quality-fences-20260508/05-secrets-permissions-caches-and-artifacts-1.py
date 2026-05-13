from __future__ import annotations

from pathlib import PurePosixPath


SENSITIVE_WORDS = ("token", "secret", "password", "api_key")


def redact_log_line(line: str) -> str:
    lowered = line.lower()
    if any(word in lowered for word in SENSITIVE_WORDS):
        return "[REDACTED CI LOG LINE]"
    return line


def artifact_path_is_safe(path_text: str) -> bool:
    path = PurePosixPath(path_text)
    if path.is_absolute() or ".." in path.parts:
        return False
    if path.suffix not in {".txt", ".xml", ".json", ".html"}:
        return False
    return path.parts[0] in {"reports", "coverage", "test-results"}


sample_lines = ["tests passed", "API_TOKEN=abc123 should not be shown"]
print([redact_log_line(line) for line in sample_lines])
print(artifact_path_is_safe("reports/pytest-summary.txt"))
print(artifact_path_is_safe("../private/customer-data.csv"))
from __future__ import annotations

from dataclasses import dataclass, asdict
import json
import stat
import unittest


SECRET_HINTS = ("secret", "token", "password", "credential", ".env")


@dataclass(frozen=True)
class AuditRecord:
    relative_path: str
    kind: str
    permission_mode: int
    size_bytes: int
    is_symlink: bool


@dataclass(frozen=True)
class ReviewFinding:
    relative_path: str
    severity: str
    rule: str
    evidence: str
    suggested_action: str


def has_world_write(permission_mode: int) -> bool:
    return bool(stat.S_IMODE(permission_mode) & stat.S_IWOTH)


def looks_secret_named(path_text: str) -> bool:
    lowered = path_text.lower()
    return any(hint in lowered for hint in SECRET_HINTS)


def review_record(record: AuditRecord, large_file_threshold: int) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    if has_world_write(record.permission_mode):
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="high",
            rule="world-writable",
            evidence=f"mode={oct(stat.S_IMODE(record.permission_mode))}",
            suggested_action="Review owner and narrow write permission if the service does not require it.",
        ))
    if looks_secret_named(record.relative_path):
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="medium",
            rule="secret-looking-name",
            evidence="path name contains a sensitive keyword",
            suggested_action="Do not read contents; confirm storage location and access policy.",
        ))
    if record.is_symlink:
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="medium",
            rule="symlink-present",
            evidence="entry is a symbolic link",
            suggested_action="Review target before trusting scope or permissions.",
        ))
    if record.size_bytes > large_file_threshold:
        findings.append(ReviewFinding(
            relative_path=record.relative_path,
            severity="low",
            rule="large-file",
            evidence=f"size_bytes={record.size_bytes}",
            suggested_action="Review retention, rotation, or artifact cleanup policy.",
        ))
    return findings


class ReviewTests(unittest.TestCase):
    def test_world_writable_file_is_flagged(self) -> None:
        record = AuditRecord("uploads/tmp.txt", "file", 0o666, 20, False)
        findings = review_record(record, large_file_threshold=1000)
        self.assertEqual(findings[0].rule, "world-writable")

    def test_secret_named_file_does_not_need_content_reading(self) -> None:
        record = AuditRecord("config/service-token.txt", "file", 0o600, 12, False)
        findings = review_record(record, large_file_threshold=1000)
        self.assertEqual(findings[0].rule, "secret-looking-name")
        self.assertIn("Do not read contents", findings[0].suggested_action)

    def test_review_plan_is_json_ready(self) -> None:
        record = AuditRecord("logs/app.log", "file", 0o644, 5000, False)
        findings = review_record(record, large_file_threshold=100)
        payload = json.dumps([asdict(item) for item in findings], sort_keys=True)
        self.assertIn("large-file", payload)


if __name__ == "__main__":
    unittest.main()
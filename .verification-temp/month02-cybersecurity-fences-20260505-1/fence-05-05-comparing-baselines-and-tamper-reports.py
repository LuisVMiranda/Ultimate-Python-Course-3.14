from __future__ import annotations

import hmac
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class ManifestEntry:
    relative_path: str
    size_bytes: int
    sha256: str


@dataclass(frozen=True)
class IntegrityFinding:
    relative_path: str
    status: str
    message: str


def compare_manifests(
    baseline: list[ManifestEntry],
    current: list[ManifestEntry],
) -> list[IntegrityFinding]:
    baseline_by_path = {entry.relative_path: entry for entry in baseline}
    current_by_path = {entry.relative_path: entry for entry in current}
    findings: list[IntegrityFinding] = []

    for relative_path in sorted(baseline_by_path | current_by_path):
        old = baseline_by_path.get(relative_path)
        new = current_by_path.get(relative_path)
        if old is None and new is not None:
            findings.append(IntegrityFinding(relative_path, "added", "file is new in current snapshot"))
        elif old is not None and new is None:
            findings.append(IntegrityFinding(relative_path, "deleted", "file from baseline is missing"))
        elif old is not None and new is not None:
            same_size = old.size_bytes == new.size_bytes
            same_digest = hmac.compare_digest(old.sha256, new.sha256)
            status = "unchanged" if same_size and same_digest else "changed"
            message = "file matches baseline" if status == "unchanged" else "file differs from baseline"
            findings.append(IntegrityFinding(relative_path, status, message))

    return findings


def write_report(findings: list[IntegrityFinding], destination: Path) -> None:
    payload = {
        "summary": {status: sum(1 for finding in findings if finding.status == status) for status in sorted({f.status for f in findings})},
        "findings": [asdict(finding) for finding in findings],
        "note": "Changed files require authorized human review before conclusions.",
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


class ManifestComparisonTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-lesson05")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)

    def test_classifies_changed_added_deleted_and_unchanged(self) -> None:
        baseline = [
            ManifestEntry("app.py", 10, "a" * 64),
            ManifestEntry("config.json", 12, "b" * 64),
            ManifestEntry("old.txt", 3, "c" * 64),
        ]
        current = [
            ManifestEntry("app.py", 10, "a" * 64),
            ManifestEntry("config.json", 13, "d" * 64),
            ManifestEntry("new.txt", 5, "e" * 64),
        ]
        statuses = {finding.relative_path: finding.status for finding in compare_manifests(baseline, current)}
        self.assertEqual(statuses["app.py"], "unchanged")
        self.assertEqual(statuses["config.json"], "changed")
        self.assertEqual(statuses["old.txt"], "deleted")
        self.assertEqual(statuses["new.txt"], "added")

    def test_report_contains_careful_note(self) -> None:
        destination = self.base / "report.json"
        write_report([IntegrityFinding("app.py", "changed", "file differs from baseline")], destination)
        report = json.loads(destination.read_text(encoding="utf-8"))
        self.assertIn("human review", report["note"])


if __name__ == "__main__":
    unittest.main()

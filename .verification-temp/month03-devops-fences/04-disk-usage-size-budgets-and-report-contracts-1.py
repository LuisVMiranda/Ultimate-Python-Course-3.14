from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


@dataclass(frozen=True)
class FileSizeEntry:
    relative_path: str
    size_bytes: int


@dataclass(frozen=True)
class DiskFacts:
    total_bytes: int
    used_bytes: int
    free_bytes: int


@dataclass(frozen=True)
class SizeReport:
    root: str
    file_count: int
    project_size_bytes: int
    budget_bytes: int
    over_budget: bool
    free_bytes: int
    low_free_space: bool
    largest_files: list[FileSizeEntry]


def collect_disk_facts(path: Path) -> DiskFacts:
    usage = shutil.disk_usage(path)
    return DiskFacts(
        total_bytes=usage.total,
        used_bytes=usage.used,
        free_bytes=usage.free,
    )


def build_size_report(
    root: Path,
    files: list[FileSizeEntry],
    budget_bytes: int,
    disk_facts: DiskFacts,
    low_free_threshold_bytes: int,
) -> SizeReport:
    if budget_bytes < 1:
        raise ValueError("budget_bytes must be positive")
    if low_free_threshold_bytes < 0:
        raise ValueError("low_free_threshold_bytes cannot be negative")

    total = sum(entry.size_bytes for entry in files)
    largest = sorted(files, key=lambda entry: entry.size_bytes, reverse=True)[:5]
    return SizeReport(
        root=str(root),
        file_count=len(files),
        project_size_bytes=total,
        budget_bytes=budget_bytes,
        over_budget=total > budget_bytes,
        free_bytes=disk_facts.free_bytes,
        low_free_space=disk_facts.free_bytes < low_free_threshold_bytes,
        largest_files=largest,
    )


class SizeReportTests(unittest.TestCase):
    def test_budget_flag_uses_project_size(self) -> None:
        files = [
            FileSizeEntry("logs/app.log", 700),
            FileSizeEntry("reports/audit.json", 400),
        ]
        report = build_size_report(
            Path("server-audit-lab"),
            files,
            budget_bytes=1000,
            disk_facts=DiskFacts(total_bytes=10_000, used_bytes=2_000, free_bytes=8_000),
            low_free_threshold_bytes=500,
        )
        self.assertTrue(report.over_budget)
        self.assertFalse(report.low_free_space)

    def test_largest_files_are_sorted(self) -> None:
        files = [FileSizeEntry("a", 1), FileSizeEntry("b", 9), FileSizeEntry("c", 3)]
        report = build_size_report(Path("."), files, 100, DiskFacts(1000, 100, 900), 100)
        self.assertEqual([entry.relative_path for entry in report.largest_files], ["b", "c", "a"])

    def test_report_is_json_ready(self) -> None:
        report = build_size_report(Path("."), [], 100, DiskFacts(1000, 100, 900), 100)
        payload = json.dumps(asdict(report), sort_keys=True)
        self.assertIn("project_size_bytes", payload)


if __name__ == "__main__":
    unittest.main()
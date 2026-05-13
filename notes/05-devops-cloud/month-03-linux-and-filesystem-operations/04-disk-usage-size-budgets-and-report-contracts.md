# 04 - Disk Usage, Size Budgets, And Report Contracts

## ðŸŽ¯ Learning Outcomes

By the end of this lesson, you will be able to:

- Explain disk usage and project size in operational terms.
- Use `shutil.disk_usage()` safely.
- Calculate bounded folder size from scanned files.
- Design a report contract that separates evidence from interpretation.
- Test size-budget logic without relying on real server capacity.

## ðŸ§  Layman Explanation

Disk space is like storage in a small office. You can know the office has a certain total capacity, but you also need to know which cabinet is filling up. A server may have enough disk space overall while one application folder is growing too fast.

A size budget is a planned limit. It says, "This project folder should stay under this amount." A report contract is the shape of the evidence your script promises to produce every time.

> Mental model: disk evidence is useful when it is measured, bounded, and reported in the same shape every run.

## ðŸŒ Why This Matters

DevOps teams care about disk usage because full disks can break deployments, logs, queues, databases, uploads, and operating-system updates. The goal is not to panic over every large file. The goal is to detect growth early enough to respond calmly.

Good audit scripts produce two kinds of information:

| Information Type | Example | Purpose |
|---|---|---|
| Evidence | `project_size_bytes: 128000` | Factual measurement |
| Interpretation | `over_budget: true` | Decision helper |
| Context | `max_entries: 500` | Explains scan limits |
| Warnings | `scan_truncated: true` | Reveals incomplete evidence |

## ðŸ“š Concept Walkthrough

`shutil.disk_usage(path)` returns total, used, and free bytes for the filesystem containing the path. That is different from summing the sizes of files under a project folder. Both can be useful, but they answer different questions.

| Measurement | Question Answered | Caveat |
|---|---|---|
| Filesystem free space | How much space is free on this mounted filesystem? | Depends on the path's mounted volume. |
| Project file total | How large are the scanned files? | Depends on scan depth and entry limits. |
| Largest files | Which files deserve review first? | May exclude skipped or unreadable paths. |
| Budget flag | Is this folder above our planned limit? | The budget must be chosen by the team. |

## ðŸ’» Code Example

This example summarizes size evidence from scan entries and uses injected disk facts for testability.

```python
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
```

## âš ï¸ Common Mistakes

| Mistake | Problem | Safer Practice |
|---|---|---|
| Confusing free disk space with project size | They answer different questions. | Report both with clear field names. |
| Hard-coding one universal budget | Applications have different needs. | Make budgets configurable. |
| Hiding scan limits | Reviewers may overtrust incomplete data. | Include limits and truncation flags. |
| Reporting only human text | Machines cannot compare it easily. | Use JSON for evidence plus optional text summaries. |

## ðŸ’¡ Reminder

A report is a contract. Once teammates depend on field names, changing them casually can break dashboards, tests, or runbooks.

## ðŸ§¼ Clean-Code Lens

- Use bytes internally and format human-readable text at the edge.
- Validate budget values before analysis.
- Keep disk facts injectable so tests are deterministic.
- Sort largest-file output consistently.
- Separate measurement from alert policy.

## ðŸ§ª Practice Tasks

1. Add a `format_bytes()` helper for text summaries while keeping JSON values in bytes.
2. Add a `scan_truncated` field to the report contract.
3. Write a test for low free space using fake `DiskFacts`.

## âœ… Knowledge Check

1. What is the difference between filesystem free space and project size?
2. Why should budget values be configurable?
3. Why should JSON reports use bytes rather than formatted strings for numeric fields?
4. What does a report contract protect?
5. Why is injected disk data useful for tests?

## ðŸ”‘ Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: bytes input, KB/MB labels, keep JSON numeric
END

TASK 2
BEGIN
  CONSIDER: boolean field, entry limit reached, report context
END

TASK 3
BEGIN
  CONSIDER: fake free_bytes, threshold, assert low_free_space
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: volume capacity, scanned files, config, machine-readable numbers, deterministic tests
END
```

## ðŸ”— Resources

- [Python 3.14 shutil documentation: disk_usage](https://docs.python.org/3.14/library/shutil.html#shutil.disk_usage)
- [Python 3.14 json documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)

## ðŸ§­ Takeaways

- Disk usage and project size are related but different.
- Budgets turn raw measurements into review signals.
- Report contracts make automation dependable.
- Testable audit code injects environment facts instead of depending on the real machine.

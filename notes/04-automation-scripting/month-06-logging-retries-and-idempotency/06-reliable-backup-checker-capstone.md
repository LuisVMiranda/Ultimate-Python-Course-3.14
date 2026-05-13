# Reliable Backup Checker Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine logging, fingerprints, manifests, and reports in one automation project.
- Compare a source folder with a backup folder without deleting or overwriting anything.
- Flag missing and stale backup files using SHA-256 fingerprints.
- Test a backup checker with workspace-local folders and private-safe evidence.

## 🧠 Layman Explanation

A backup checker is a careful inspector. It does not assume the backup is healthy because the folder exists. It compares the source files with the backup files, writes down what matches, and clearly lists what needs review.

> Key mental model: a backup you have not checked is only a hope.

## 🌍 Why This Matters

Small companies, schools, freelancers, and internal teams often depend on simple folder backups. A professional Python script can add value by checking backup completeness, producing a report, and leaving a manifest that future runs can compare. The script must be conservative: no deletes, no surprise overwrites, no raw private contents in the report.

| Component | Responsibility | Professional Habit |
|---|---|---|
| Scanner | Find source files | Use relative names and skip directories |
| Fingerprinter | Hash file bytes | Compare content, not just filenames |
| Classifier | Mark missing, stale, or current | Make review categories explicit |
| Reporter | Write Markdown and JSON | Keep output private-safe |
| Tests | Create controlled folders | Prove behavior without touching real backups |

## 📚 Concept Walkthrough

This capstone checks a backup layout where the backup folder should mirror the source folder. If `source/invoices/may.txt` exists, the checker expects `backup/invoices/may.txt`.

The checker writes:

- a Markdown report for human review,
- a JSON manifest for future automation,
- log messages with counts and output names.

It intentionally does not copy files. Copying can be a later tool, but checking first keeps this capstone safe and reviewable.

## 💻 Code Example

```python
import hashlib
import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path
import unittest


LOGGER_NAME = "backup_check.capstone"


@dataclass(frozen=True)
class BackupItem:
    relative_name: str
    status: str
    source_sha256: str
    backup_sha256: str
    size_bytes: int


@dataclass(frozen=True)
class BackupSummary:
    checked_files: int
    current_files: int
    missing_files: int
    stale_files: int


@dataclass(frozen=True)
class BackupRun:
    job_name: str
    status: str
    summary: BackupSummary
    items: list[BackupItem]
    report_name: str
    manifest_name: str


def safe_relative_name(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scan_source_files(source_root: Path) -> list[Path]:
    return sorted(path for path in source_root.rglob("*") if path.is_file())


def compare_backup(source_root: Path, backup_root: Path) -> list[BackupItem]:
    items: list[BackupItem] = []
    for source_path in scan_source_files(source_root):
        relative_name = safe_relative_name(source_root, source_path)
        backup_path = backup_root / relative_name
        source_hash = hash_file(source_path)
        size_bytes = source_path.stat().st_size

        if not backup_path.exists():
            items.append(BackupItem(relative_name, "missing", source_hash, "", size_bytes))
            continue

        backup_hash = hash_file(backup_path)
        status = "current" if backup_hash == source_hash else "stale"
        items.append(BackupItem(relative_name, status, source_hash, backup_hash, size_bytes))
    return items


def summarize_items(items: list[BackupItem]) -> BackupSummary:
    return BackupSummary(
        checked_files=len(items),
        current_files=sum(item.status == "current" for item in items),
        missing_files=sum(item.status == "missing" for item in items),
        stale_files=sum(item.status == "stale" for item in items),
    )


def build_markdown_report(summary: BackupSummary, items: list[BackupItem]) -> str:
    lines = [
        "# Reliable Backup Check Report",
        "",
        "## Summary",
        "",
        f"- Checked files: {summary.checked_files}",
        f"- Current files: {summary.current_files}",
        f"- Missing files: {summary.missing_files}",
        f"- Stale files: {summary.stale_files}",
        "",
        "## Review Items",
        "",
    ]
    review_items = [item for item in items if item.status != "current"]
    if not review_items:
        lines.append("- No review items found.")
    else:
        for item in review_items:
            lines.append(f"- `{item.relative_name}`: {item.status}")
    return "\n".join(lines) + "\n"


def write_backup_outputs(output_dir: Path, items: list[BackupItem], logger: logging.Logger) -> BackupRun:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize_items(items)
    status = "success" if summary.missing_files == 0 and summary.stale_files == 0 else "review"
    report_name = "backup-check-report.md"
    manifest_name = "backup-check-manifest.json"

    report_path = output_dir / report_name
    manifest_path = output_dir / manifest_name
    report_path.write_text(build_markdown_report(summary, items), encoding="utf-8")

    run = BackupRun(
        job_name="reliable-backup-checker",
        status=status,
        summary=summary,
        items=items,
        report_name=report_name,
        manifest_name=manifest_name,
    )
    manifest_path.write_text(json.dumps(asdict(run), indent=2, sort_keys=True), encoding="utf-8")

    logger.warning(
        "backup check needs review: missing=%s stale=%s report=%s",
        summary.missing_files,
        summary.stale_files,
        report_name,
    ) if status == "review" else logger.info("backup check current: files=%s report=%s", summary.checked_files, report_name)
    return run


def run_backup_checker(source_root: Path, backup_root: Path, output_dir: Path, logger: logging.Logger) -> BackupRun:
    if not source_root.exists() or not source_root.is_dir():
        raise ValueError("source_root must be an existing directory")
    if not backup_root.exists() or not backup_root.is_dir():
        raise ValueError("backup_root must be an existing directory")
    items = compare_backup(source_root, backup_root)
    return write_backup_outputs(output_dir, items, logger)


class BackupCheckerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "backup-checker-capstone"
        self.source = self.workspace / "source"
        self.backup = self.workspace / "backup"
        self.output = self.workspace / "output"
        for folder in [self.source, self.backup, self.output]:
            folder.mkdir(parents=True, exist_ok=True)
            for path in folder.rglob("*"):
                if path.is_file():
                    path.unlink()

    def test_reports_current_missing_and_stale_files(self) -> None:
        (self.source / "current.txt").write_text("same\n", encoding="utf-8")
        (self.backup / "current.txt").write_text("same\n", encoding="utf-8")
        (self.source / "missing.txt").write_text("not backed up\n", encoding="utf-8")
        (self.source / "stale.txt").write_text("new\n", encoding="utf-8")
        (self.backup / "stale.txt").write_text("old\n", encoding="utf-8")
        logger = logging.getLogger(LOGGER_NAME)

        with self.assertLogs(LOGGER_NAME, level="WARNING") as captured:
            run = run_backup_checker(self.source, self.backup, self.output, logger)

        self.assertEqual(run.status, "review")
        self.assertEqual(run.summary.current_files, 1)
        self.assertEqual(run.summary.missing_files, 1)
        self.assertEqual(run.summary.stale_files, 1)
        report = (self.output / run.report_name).read_text(encoding="utf-8")
        self.assertIn("`missing.txt`: missing", report)
        self.assertIn("`stale.txt`: stale", report)
        self.assertNotIn(str(self.source), report)
        self.assertIn("backup check needs review", captured.output[0])

    def test_success_when_backup_matches_source(self) -> None:
        (self.source / "ready.txt").write_text("ready\n", encoding="utf-8")
        (self.backup / "ready.txt").write_text("ready\n", encoding="utf-8")
        logger = logging.getLogger(LOGGER_NAME)

        with self.assertLogs(LOGGER_NAME, level="INFO") as captured:
            run = run_backup_checker(self.source, self.backup, self.output, logger)

        self.assertEqual(run.status, "success")
        self.assertEqual(run.summary.current_files, 1)
        self.assertEqual(run.summary.missing_files, 0)
        manifest = json.loads((self.output / run.manifest_name).read_text(encoding="utf-8"))
        self.assertEqual(manifest["summary"]["checked_files"], 1)
        self.assertIn("backup check current", captured.output[0])

    def test_rejects_missing_roots(self) -> None:
        logger = logging.getLogger(LOGGER_NAME)

        with self.assertRaises(ValueError):
            run_backup_checker(self.workspace / "missing-source", self.backup, self.output, logger)


if __name__ == "__main__":
    unittest.main()
```

The tests create controlled folders inside `.verification-temp`. The report uses relative names only. The manifest stores hashes, sizes, statuses, and output names, not file contents.

## ⚠️ Common Mistakes

- Assuming a backup is current because the filename exists.
- Writing a checker that silently fixes files before reporting what was wrong.
- Publishing absolute source and backup paths in reports.
- Comparing only file sizes instead of content fingerprints.
- Running the checker against important folders without tests on a fake workspace first.

## 💡 Reminder

Backup automation should earn trust by showing evidence, not by being noisy or destructive.

## 🧼 Clean-Code Lens

- Keep scanning, hashing, classification, reporting, and output writing separate.
- Use relative names in review artifacts.
- Raise clear errors for invalid roots.
- Keep the checker read-only with respect to source and backup folders.
- Test current, missing, stale, and invalid-root scenarios.

## 🧪 Practice Tasks

1. Add support for nested folders and confirm relative names stay clean.
2. Add an `extra_in_backup` category for files that exist only in the backup folder.
3. Add a timestamp to the manifest without making tests fragile.
4. Add an optional ignore list for cache files.
5. Write a README snippet explaining how a human should act on the report.

## ✅ Knowledge Check

1. Why does the checker compare hashes instead of only filenames?
2. Why does the capstone avoid copying or deleting files?
3. What makes a file `stale`?
4. Why should the report avoid absolute paths?
5. Which tests prove the checker is useful before touching real backups?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: content evidence, conservative checking, source hash differs from backup hash, privacy, current/missing/stale tests
  WATCH: checker reports first; repair tool can be separate later
END

PRACTICE
BEGIN
  CONSIDER: rglob nested files, backup-only scan, injected timestamp, ignore rules, human review workflow
  WATCH: no raw file contents in public report
END
```

## 🔗 Resources

- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A backup checker should compare content, not just names.
- Conservative automation reports evidence before taking action.
- Professional scripts leave logs, manifests, and tests that make reruns trustworthy.

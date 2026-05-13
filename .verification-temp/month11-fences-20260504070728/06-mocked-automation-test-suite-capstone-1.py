from __future__ import annotations

import hashlib
import json
import shutil
import unittest
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class FileRecord:
    path: Path
    generated: bool


@dataclass(frozen=True)
class CleanupPlan:
    status: str
    approved_files: tuple[Path, ...]
    fingerprint: str
    reason: str


@dataclass(frozen=True)
class RunReport:
    status: str
    approved_count: int
    removed_count: int
    fingerprint: str
    generated_at: str
    schema_version: int = 1


class FakeClock:
    def now(self) -> datetime:
        return datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc)


class FakeNotifier:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def send(self, message: str) -> None:
        if "\n" in message:
            raise ValueError("notification message must be one line")
        self.messages.append(message)


def require_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    target = candidate.resolve()
    if root.anchor == str(root):
        raise ValueError("refusing filesystem root")
    if not target.is_relative_to(root):
        raise ValueError("path outside workspace")
    return target


def plan_fingerprint(files: tuple[Path, ...]) -> str:
    payload = "\n".join(str(path.as_posix()) for path in sorted(files)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_cleanup_plan(workspace: Path, records: tuple[FileRecord, ...], apply: bool) -> CleanupPlan:
    approved: list[Path] = []
    for record in records:
        try:
            safe_path = require_inside_workspace(workspace, record.path)
        except ValueError as error:
            return CleanupPlan("blocked", (), plan_fingerprint(()), str(error))
        if record.generated:
            approved.append(safe_path)

    status = "ready-to-apply" if apply else "dry-run"
    return CleanupPlan(status, tuple(approved), plan_fingerprint(tuple(approved)), "plan built")


def apply_cleanup_plan(plan: CleanupPlan) -> int:
    if plan.status != "ready-to-apply":
        return 0

    removed = 0
    for file_path in plan.approved_files:
        if file_path.is_file():
            file_path.unlink()
            removed += 1
    return removed


def write_run_report(report: RunReport, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(asdict(report), indent=2, sort_keys=True),
        encoding="utf-8",
        newline="\n",
    )
    return output_path


def run_cleanup_workflow(
    workspace: Path,
    records: tuple[FileRecord, ...],
    apply: bool,
    clock: FakeClock,
    notifier: FakeNotifier,
    report_path: Path,
) -> RunReport:
    plan = build_cleanup_plan(workspace, records, apply)
    removed = apply_cleanup_plan(plan)
    report = RunReport(
        status=plan.status,
        approved_count=len(plan.approved_files),
        removed_count=removed,
        fingerprint=plan.fingerprint,
        generated_at=clock.now().isoformat(),
    )
    write_run_report(report, report_path)
    notifier.send(f"cleanup {report.status}: {report.removed_count} removed")
    return report


class AutomationSuiteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "month11-capstone"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        self.generated = self.workspace / "old-report.generated"
        self.keep = self.workspace / "keep.txt"
        self.generated.write_text("synthetic generated file\n", encoding="utf-8", newline="\n")
        self.keep.write_text("synthetic keeper\n", encoding="utf-8", newline="\n")
        self.clock = FakeClock()
        self.notifier = FakeNotifier()

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def test_dry_run_writes_evidence_without_removing_file(self) -> None:
        records = (FileRecord(self.generated, generated=True), FileRecord(self.keep, generated=False))
        report = run_cleanup_workflow(
            self.workspace,
            records,
            apply=False,
            clock=self.clock,
            notifier=self.notifier,
            report_path=self.workspace / "reports" / "dry-run.json",
        )

        self.assertEqual(report.status, "dry-run")
        self.assertEqual(report.removed_count, 0)
        self.assertTrue(self.generated.exists())
        self.assertEqual(self.notifier.messages, ["cleanup dry-run: 0 removed"])

    def test_apply_removes_only_approved_generated_file(self) -> None:
        records = (FileRecord(self.generated, generated=True), FileRecord(self.keep, generated=False))
        report = run_cleanup_workflow(
            self.workspace,
            records,
            apply=True,
            clock=self.clock,
            notifier=self.notifier,
            report_path=self.workspace / "reports" / "apply.json",
        )

        self.assertEqual(report.status, "ready-to-apply")
        self.assertEqual(report.removed_count, 1)
        self.assertFalse(self.generated.exists())
        self.assertTrue(self.keep.exists())

    def test_outside_path_blocks_and_does_not_remove(self) -> None:
        outside = Path(".verification-temp") / "outside-capstone.generated"
        outside.parent.mkdir(parents=True, exist_ok=True)
        outside.write_text("synthetic outside file\n", encoding="utf-8", newline="\n")
        records = (FileRecord(outside, generated=True),)

        report = run_cleanup_workflow(
            self.workspace,
            records,
            apply=True,
            clock=self.clock,
            notifier=self.notifier,
            report_path=self.workspace / "reports" / "blocked.json",
        )

        self.assertEqual(report.status, "blocked")
        self.assertEqual(report.removed_count, 0)
        self.assertTrue(outside.exists())
        outside.unlink()

    def test_report_contract_is_json_and_idempotent(self) -> None:
        records = (FileRecord(self.generated, generated=True),)
        first = run_cleanup_workflow(
            self.workspace,
            records,
            apply=False,
            clock=self.clock,
            notifier=self.notifier,
            report_path=self.workspace / "reports" / "first.json",
        )
        second = run_cleanup_workflow(
            self.workspace,
            records,
            apply=False,
            clock=self.clock,
            notifier=self.notifier,
            report_path=self.workspace / "reports" / "second.json",
        )
        loaded = json.loads((self.workspace / "reports" / "second.json").read_text(encoding="utf-8"))

        self.assertEqual(first.fingerprint, second.fingerprint)
        self.assertEqual(loaded["schema_version"], 1)
        self.assertEqual(loaded["generated_at"], "2026-05-04T12:00:00+00:00")


if __name__ == "__main__":
    unittest.main()

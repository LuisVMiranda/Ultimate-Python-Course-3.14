# Mocked Automation Test Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a realistic mocked test suite for an automation workflow.
- Separate scan, plan, apply, notify, and report responsibilities.
- Prove dry-run behavior before destructive behavior.
- Mock notification delivery and clock behavior.
- Test blocked paths, idempotent fingerprints, and JSON evidence.

## 🧠 Layman Explanation

This capstone is a rehearsal room for a cleanup robot. The robot gets a list of generated files, decides which ones are safe to remove, writes a report, and tells a teammate what happened. The tests use fake files, a fake clock, and a fake notifier so the rehearsal cannot damage real work.

> Key mental model: a trustworthy automation suite proves what would happen, what must never happen, and what evidence remains afterward.

## 🌍 Why This Matters

Many internal tools start as "just a script." Then they become scheduled jobs, support utilities, QA helpers, and team workflows. Before that happens, the script needs tests that protect people from accidental deletes, duplicate notifications, private data exposure, and unclear evidence.

This capstone applies the Automation and Scripting Agent's safe-rerun design, the Testing and Quality Agent's mocked boundary strategy, the Cybersecurity Agent's destructive-operation safeguards, and the Performance Agent's fast-suite requirement.

## 📚 Concept Walkthrough

| Component | Responsibility | Test Strategy |
|---|---|---|
| `FileRecord` | Synthetic file metadata | no private file contents |
| `build_cleanup_plan` | Decide what could be removed | pure unit tests |
| `apply_cleanup_plan` | Remove approved generated files | sandbox filesystem tests |
| `FakeNotifier` | Capture alert delivery | spy-style fake |
| `write_run_report` | Persist JSON evidence | schema assertions |
| `AutomationSuiteTests` | Protect workflow behavior | dry-run, apply, blocked, regression |

## 💻 Code Example

```python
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
```

This capstone keeps the workflow realistic without touching real files outside the fixture. The suite proves dry-run safety, apply behavior, blocked paths, notifier interaction, report schema, and stable fingerprints.

## ⚠️ Common Mistakes

- Calling the real notifier in a test.
- Deleting files before proving the dry-run plan.
- Writing reports without testing their schema.
- Letting outside paths produce partial cleanup.
- Making the test suite depend on the real current time.

## 💡 Reminder

The capstone suite should make unsafe behavior boringly visible: either blocked, dry-run only, or proven inside a sandbox.

## 🧼 Clean-Code Lens

- Separate planning, applying, reporting, and notification.
- Keep fake boundaries explicit in test setup.
- Validate workspace boundaries before approving files.
- Use deterministic timestamps for evidence tests.
- Keep generated report data synthetic and reviewable.

## 🧪 Practice Tasks

1. Add a `skipped_count` field to `RunReport`.
2. Add a test for an empty records tuple.
3. Add a guard that refuses to write reports outside the workspace.
4. Replace `FakeNotifier` with a strict `unittest.mock` object and compare readability.
5. Add a regression test that proves a blocked path sends a one-line notification.

## ✅ Knowledge Check

1. Why does the workflow separate planning from applying?
2. What does the fake clock make deterministic?
3. Why does an outside path return a blocked report?
4. What does the idempotency test compare?
5. Why is the notifier fake instead of real?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: FileRecord, CleanupPlan, RunReport, FakeClock, FakeNotifier
  WATCH: outside path, real notification, real private files, non-deterministic time
  REVIEW: dry-run, apply, blocked, JSON schema, fingerprint stability
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)

## 🧭 Takeaways

- A mocked automation suite proves decisions, side effects, and evidence separately.
- Dry-run, apply, blocked, and idempotent paths all deserve tests.
- Safe automation testing uses synthetic data, deterministic time, and explicit boundaries.

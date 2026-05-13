import hashlib
import json
from dataclasses import dataclass, asdict
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo
import unittest


BUSINESS_ZONE = ZoneInfo("America/Sao_Paulo")
VALID_STATUSES = {"done", "open", "blocked"}
VALID_CATEGORIES = {"support", "content", "operations", "sales"}


@dataclass(frozen=True)
class TaskEvent:
    category: str
    status: str


@dataclass(frozen=True)
class RunRecord:
    job_name: str
    run_date: str
    input_fingerprint: str
    status: str
    output_name: str
    reason: str


def is_due(now: datetime, run_at: time) -> bool:
    if now.tzinfo is None or now.tzinfo.utcoffset(now) is None:
        raise ValueError("now must be timezone-aware")
    local_now = now.astimezone(BUSINESS_ZONE)
    scheduled_today = datetime.combine(local_now.date(), run_at, tzinfo=BUSINESS_ZONE)
    return local_now >= scheduled_today


def fingerprint_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_task_events(path: Path) -> tuple[list[TaskEvent], list[str]]:
    try:
        raw_events = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        return [], [f"input could not be read: {exc}"]

    if not isinstance(raw_events, list):
        return [], ["input must be a JSON list"]

    accepted: list[TaskEvent] = []
    rejected: list[str] = []
    for index, raw in enumerate(raw_events, start=1):
        if not isinstance(raw, dict):
            rejected.append(f"event {index}: not an object")
            continue

        category = raw.get("category")
        status = raw.get("status")
        if category not in VALID_CATEGORIES:
            rejected.append(f"event {index}: unsupported category")
            continue
        if status not in VALID_STATUSES:
            rejected.append(f"event {index}: unsupported status")
            continue

        accepted.append(TaskEvent(category=category, status=status))
    return accepted, rejected


def summarize_events(events: list[TaskEvent]) -> dict[str, dict[str, int]]:
    summary = {
        category: {status: 0 for status in sorted(VALID_STATUSES)}
        for category in sorted(VALID_CATEGORIES)
    }
    for event in events:
        summary[event.category][event.status] += 1
    return summary


def build_markdown_report(run_date: str, events: list[TaskEvent], rejected: list[str]) -> str:
    summary = summarize_events(events)
    lines = [
        f"# Daily Task Report - {run_date}",
        "",
        "## Summary",
        "",
        f"- Accepted events: {len(events)}",
        f"- Rejected events: {len(rejected)}",
        "",
        "## Counts By Category",
        "",
        "| Category | Done | Open | Blocked |",
        "|---|---:|---:|---:|",
    ]
    for category, counts in summary.items():
        total = counts["done"] + counts["open"] + counts["blocked"]
        if total > 0:
            lines.append(f"| {category} | {counts['done']} | {counts['open']} | {counts['blocked']} |")

    if rejected:
        lines.extend(["", "## Review Needed", ""])
        for reason in rejected:
            lines.append(f"- {reason}")

    return "\n".join(lines) + "\n"


def load_ledger(path: Path) -> list[RunRecord]:
    if not path.exists():
        return []
    raw_records = json.loads(path.read_text(encoding="utf-8"))
    return [RunRecord(**record) for record in raw_records]


def save_ledger(path: Path, records: list[RunRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(record) for record in records]
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def duplicate_success(records: list[RunRecord], run_date: str, fingerprint: str) -> bool:
    return any(
        record.run_date == run_date
        and record.input_fingerprint == fingerprint
        and record.status in {"success", "success_with_review"}
        for record in records
    )


def run_daily_report(
    input_path: Path,
    output_dir: Path,
    ledger_path: Path,
    now: datetime,
    run_at: time = time(8, 0),
) -> RunRecord:
    run_date = now.astimezone(BUSINESS_ZONE).date().isoformat()
    records = load_ledger(ledger_path)

    if not is_due(now, run_at):
        record = RunRecord("daily-task-report", run_date, "", "skipped", "", "not due yet")
        save_ledger(ledger_path, records + [record])
        return record

    try:
        fingerprint = fingerprint_file(input_path)
    except FileNotFoundError as exc:
        record = RunRecord("daily-task-report", run_date, "", "failed", "", f"input missing: {exc.filename}")
        save_ledger(ledger_path, records + [record])
        return record

    if duplicate_success(records, run_date, fingerprint):
        record = RunRecord("daily-task-report", run_date, fingerprint, "skipped", "", "same input already reported")
        save_ledger(ledger_path, records + [record])
        return record

    events, rejected = load_task_events(input_path)
    output_name = f"{run_date}-daily-task-report.md"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / output_name
    output_path.write_text(build_markdown_report(run_date, events, rejected), encoding="utf-8")

    status = "success" if not rejected else "success_with_review"
    reason = "report written" if not rejected else "report written with rejected events"
    record = RunRecord("daily-task-report", run_date, fingerprint, status, output_name, reason)
    save_ledger(ledger_path, records + [record])
    return record


class DailyReportRunnerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "daily-report-runner"
        self.workspace.mkdir(parents=True, exist_ok=True)
        self.input_path = self.workspace / "task-events.json"
        self.output_dir = self.workspace / "reports"
        self.ledger_path = self.workspace / "run-ledger.json"
        for path in [self.input_path, self.ledger_path]:
            if path.exists():
                path.unlink()
        if self.output_dir.exists():
            for child in self.output_dir.glob("*.md"):
                child.unlink()

    def test_writes_daily_report_and_ledger(self) -> None:
        self.input_path.write_text(
            json.dumps(
                [
                    {"category": "support", "status": "done", "email": "user@example.test"},
                    {"category": "content", "status": "open"},
                    {"category": "sales", "status": "unknown"},
                ]
            ),
            encoding="utf-8",
        )
        now = datetime(2026, 5, 4, 8, 5, tzinfo=BUSINESS_ZONE)

        record = run_daily_report(self.input_path, self.output_dir, self.ledger_path, now)

        self.assertEqual(record.status, "success_with_review")
        report_text = (self.output_dir / record.output_name).read_text(encoding="utf-8")
        self.assertIn("| support | 1 | 0 | 0 |", report_text)
        self.assertIn("unsupported status", report_text)
        self.assertNotIn("user@example.test", report_text)
        ledger = load_ledger(self.ledger_path)
        self.assertEqual(len(ledger), 1)

    def test_skips_duplicate_success_for_same_input(self) -> None:
        self.input_path.write_text('[{"category": "support", "status": "done"}]', encoding="utf-8")
        now = datetime(2026, 5, 4, 8, 5, tzinfo=BUSINESS_ZONE)

        first = run_daily_report(self.input_path, self.output_dir, self.ledger_path, now)
        second = run_daily_report(self.input_path, self.output_dir, self.ledger_path, now)

        self.assertEqual(first.status, "success")
        self.assertEqual(second.status, "skipped")
        self.assertEqual(second.reason, "same input already reported")

    def test_skips_before_scheduled_time(self) -> None:
        self.input_path.write_text('[{"category": "support", "status": "done"}]', encoding="utf-8")
        now = datetime(2026, 5, 4, 7, 30, tzinfo=BUSINESS_ZONE)

        record = run_daily_report(self.input_path, self.output_dir, self.ledger_path, now)

        self.assertEqual(record.status, "skipped")
        self.assertEqual(record.reason, "not due yet")

    def test_records_failure_when_input_is_missing(self) -> None:
        now = datetime(2026, 5, 4, 8, 5, tzinfo=BUSINESS_ZONE)

        record = run_daily_report(self.input_path, self.output_dir, self.ledger_path, now)

        self.assertEqual(record.status, "failed")
        self.assertIn("input missing", record.reason)


if __name__ == "__main__":
    unittest.main()


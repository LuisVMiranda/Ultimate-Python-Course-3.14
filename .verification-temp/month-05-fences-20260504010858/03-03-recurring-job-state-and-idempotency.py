import hashlib
import json
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass(frozen=True)
class RunRecord:
    job_name: str
    run_date: str
    input_fingerprint: str
    status: str
    output_name: str


def file_fingerprint(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest()


def load_ledger(path: Path) -> list[RunRecord]:
    if not path.exists():
        return []
    raw_records = json.loads(path.read_text(encoding="utf-8"))
    return [RunRecord(**record) for record in raw_records]


def save_ledger(path: Path, records: list[RunRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(record) for record in records]
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def should_run(records: list[RunRecord], job_name: str, run_date: str, fingerprint: str) -> bool:
    for record in records:
        same_job = record.job_name == job_name and record.run_date == run_date
        same_input = record.input_fingerprint == fingerprint
        if same_job and same_input and record.status in {"success", "success_with_review"}:
            return False
    return True


workspace = Path(".verification-temp") / "month-05-state"
workspace.mkdir(parents=True, exist_ok=True)
input_path = workspace / "task-events.json"
ledger_path = workspace / "run-ledger.json"
input_path.write_text('[{"status": "done"}, {"status": "open"}]', encoding="utf-8")

fingerprint = file_fingerprint(input_path)
records = load_ledger(ledger_path)
print(should_run(records, "daily-task-report", "2026-05-04", fingerprint))


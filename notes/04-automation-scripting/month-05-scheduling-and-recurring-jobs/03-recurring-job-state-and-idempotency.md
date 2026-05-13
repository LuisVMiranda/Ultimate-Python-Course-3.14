# Recurring Job State and Idempotency

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain idempotency in recurring automation.
- Use input fingerprints to detect duplicate work.
- Store a small run ledger as JSON.
- Decide when a job should run again.

## 🧠 Layman Explanation

Idempotency means pressing the button twice should not create a mess. If a daily report was already generated from the same input, running the script again should say "already done" instead of creating duplicate reports or sending duplicate messages.

> Key mental model: recurring jobs should be repeatable controls, not one-shot guesses.

## 🌍 Why This Matters

Schedulers retry work. People restart laptops. Servers reboot. A script may run twice because yesterday's job was delayed or because someone manually tested it. Professional automation expects repeated attempts and keeps durable state to make the safe decision.

| Risk | Example | Idempotent Response |
|---|---|---|
| Duplicate output | Two reports for the same date | Reuse or skip same fingerprint |
| Changed input | Data file corrected after first run | Allow a new run with new fingerprint |
| Partial failure | Report wrote but ledger failed | Record enough evidence to investigate |
| Manual rerun | Operator starts script again | Explain skip reason clearly |

## 📚 Concept Walkthrough

A run ledger can be a simple JSON list at first. Each record should capture the job name, run date, input fingerprint, status, and output name. For beginner scripts, this is easier to inspect than a database.

## 💻 Code Example

```python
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
```

The ledger stores only metadata. It does not copy raw task events or private local paths into the run history.

## ⚠️ Common Mistakes

- Using only the date to decide whether a report is current.
- Recording raw input data in the ledger.
- Treating any previous run as success.
- Ignoring failed records when troubleshooting.
- Writing ledger updates in many unrelated parts of the script.

## 💡 Reminder

Idempotency is not "never run twice." It means reruns have controlled, predictable effects.

## 🧼 Clean-Code Lens

- Use small immutable records for run history.
- Store fingerprints instead of private source content.
- Keep ledger loading and saving in one module boundary.
- Treat failed, skipped, and successful runs differently.
- Make skip reasons visible to the operator.

## 🧪 Practice Tasks

1. Add a failed run record and decide whether `should_run` should return `True`.
2. Change the input file and compare the new fingerprint.
3. Add a `reason` field to `RunRecord`.
4. Explain why the ledger should avoid raw task records.
5. Write a short skip message for duplicate successful input.

## ✅ Knowledge Check

1. What does idempotency mean for recurring automation?
2. Why is an input fingerprint better than only checking the date?
3. Why should the ledger record status?
4. Why should raw input data stay out of the ledger?
5. Which function decides whether the job should run?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: controlled reruns, fingerprint, success vs failure, metadata only
  WATCH: should_run checks same job, date, fingerprint, and success
END

PRACTICE
BEGIN
  CONSIDER: failed status allows rerun, sha256 changes, reason field
  WATCH: private source content stays out of durable ledger
END
```

## 🔗 Resources

- [Official Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Recurring scripts need durable state.
- Fingerprints help detect whether input changed.
- A ledger makes reruns, skips, and failures explainable.

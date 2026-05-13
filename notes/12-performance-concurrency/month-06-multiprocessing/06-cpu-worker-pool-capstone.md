# CPU Worker Pool Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local CPU worker pool for a fictional audit workload.
- Validate input and output paths before running process work.
- Return structured worker summaries and write one privacy-safe report.
- Run deterministic tests for the capstone without touching live systems.

## 🧠 Layman Explanation

The capstone is a small factory. The parent process receives a safe local input file, divides records into batches, gives each batch to a worker process, collects the finished inspection cards, and writes one final report. Workers do not call networks, do not scan your computer, and do not write the final report themselves.

> Key mental model: the parent coordinates; workers calculate; tests prove the boundary.

This is the shape of many professional CPU batch tools: parse input once, split work carefully, compute in parallel, aggregate in one place, and leave behind a report that someone can review.

## 🌍 Why This Matters

Multiprocessing is powerful enough to create expensive mistakes. A professional tool needs boundaries: local files only, fictional data for practice, no secrets in reports, deterministic tests, conservative worker counts, and clear error messages. This capstone models those boundaries while still giving you real process-pool practice.

| Requirement | Capstone Choice | Professional Reason |
|---|---|---|
| Local-only data | Reads a generated JSON fixture | Avoids probing live systems. |
| Safe paths | Keeps output under `generated/` by default | Reduces accidental writes elsewhere. |
| CPU work | Repeated hash-based scoring | Gives workers independent calculations. |
| Structured results | Dataclass summaries | Keeps aggregation clear. |
| Test mode | `--test` flag | Makes verification repeatable. |

## 📚 Concept Walkthrough

| Part | Responsibility | Common Failure |
|---|---|---|
| Input builder | Create fictional fixture data. | Mixing real private records into practice. |
| Worker | Score one batch. | Writing shared output or using non-picklable state. |
| Orchestrator | Choose workers and collect summaries. | Oversubscribing CPU or hiding errors. |
| Reporter | Write one JSON report. | Including raw sensitive details unnecessarily. |
| Tests | Check pure logic and pool integration. | Depending on timing or live services. |

## 💻 Code Example

Save this as a standalone script when you practice. The default run creates a local fixture and report under `generated/month06-cpu-worker-pool/`. Use `--test` for deterministic checks.

```python
from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from hashlib import sha256
from os import process_cpu_count
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class AuditEvent:
    event_id: str
    category: str
    weight: int


@dataclass(frozen=True)
class BatchResult:
    batch_id: int
    events: int
    risk_score: int
    high_risk_events: int


def parse_event(raw: dict[str, Any]) -> AuditEvent:
    event_id = str(raw.get("event_id", "")).strip()
    category = str(raw.get("category", "")).strip().lower()
    weight = raw.get("weight")
    if not event_id or not category:
        raise ValueError("event_id and category are required")
    if not isinstance(weight, int) or weight < 0:
        raise ValueError(f"{event_id} has invalid weight")
    return AuditEvent(event_id=event_id, category=category, weight=weight)


def score_event(event: AuditEvent) -> int:
    payload = f"{event.event_id}:{event.category}:{event.weight}".encode("utf-8")
    for _ in range(1_500):
        payload = sha256(payload).digest()
    category_bonus = 25 if event.category in {"export", "delete", "admin"} else 5
    return (sum(payload) % 100) + event.weight + category_bonus


def score_batch(batch_id_and_events: tuple[int, tuple[AuditEvent, ...]]) -> BatchResult:
    batch_id, events = batch_id_and_events
    scores = [score_event(event) for event in events]
    return BatchResult(
        batch_id=batch_id,
        events=len(events),
        risk_score=sum(scores),
        high_risk_events=sum(1 for score in scores if score >= 100),
    )


def chunk_events(events: list[AuditEvent], batch_size: int) -> list[tuple[int, tuple[AuditEvent, ...]]]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    batches: list[tuple[int, tuple[AuditEvent, ...]]] = []
    for start in range(0, len(events), batch_size):
        batch_id = len(batches) + 1
        batches.append((batch_id, tuple(events[start : start + batch_size])))
    return batches


def load_events(path: Path) -> list[AuditEvent]:
    records = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("input JSON must contain a list of events")
    return [parse_event(record) for record in records]


def choose_workers(requested: int | None) -> int:
    available = process_cpu_count() or 1
    if requested is None:
        return min(4, available)
    if requested < 1:
        raise ValueError("workers must be at least 1")
    return min(requested, available)


def run_pool(events: list[AuditEvent], batch_size: int, workers: int) -> list[BatchResult]:
    batches = chunk_events(events, batch_size)
    if not batches:
        return []
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(score_batch, batches, chunksize=1))


def build_report(results: list[BatchResult], workers: int) -> dict[str, Any]:
    ordered = sorted(results, key=lambda result: result.batch_id)
    return {
        "summary": {
            "batches": len(ordered),
            "events": sum(result.events for result in ordered),
            "risk_score": sum(result.risk_score for result in ordered),
            "high_risk_events": sum(result.high_risk_events for result in ordered),
            "workers": workers,
        },
        "batches": [asdict(result) for result in ordered],
        "privacy_note": "Report uses fictional event ids and summary scores only.",
    }


def write_demo_input(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    records = [
        {"event_id": f"EVT-{number:03d}", "category": category, "weight": number % 17}
        for number, category in enumerate(
            ["login", "export", "view", "delete", "admin", "view"] * 6,
            start=1,
        )
    ]
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")


def write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def run_app(args: argparse.Namespace) -> Path:
    input_path = Path(args.input)
    output_path = Path(args.output)
    if args.demo:
        write_demo_input(input_path)
    events = load_events(input_path)
    workers = choose_workers(args.workers)
    results = run_pool(events, args.batch_size, workers)
    report = build_report(results, workers)
    write_report(output_path, report)
    return output_path


class CapstoneTests(unittest.TestCase):
    def test_chunk_events_rejects_zero_batch_size(self) -> None:
        with self.assertRaises(ValueError):
            chunk_events([], 0)

    def test_parse_event_rejects_bad_weight(self) -> None:
        with self.assertRaises(ValueError):
            parse_event({"event_id": "EVT-X", "category": "login", "weight": -1})

    def test_build_report_sums_results(self) -> None:
        report = build_report(
            [
                BatchResult(batch_id=2, events=3, risk_score=10, high_risk_events=1),
                BatchResult(batch_id=1, events=2, risk_score=7, high_risk_events=0),
            ],
            workers=2,
        )
        self.assertEqual(report["summary"]["events"], 5)
        self.assertEqual(report["summary"]["risk_score"], 17)
        self.assertEqual([batch["batch_id"] for batch in report["batches"]], [1, 2])

    def test_pool_integration_uses_all_events(self) -> None:
        events = [
            AuditEvent("EVT-1", "login", 1),
            AuditEvent("EVT-2", "export", 2),
            AuditEvent("EVT-3", "delete", 3),
        ]
        results = run_pool(events, batch_size=2, workers=1)
        self.assertEqual(sum(result.events for result in results), 3)

    def test_app_writes_report(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            output = run_app(
                argparse.Namespace(
                    input=base / "events.json",
                    output=base / "report.json",
                    workers=1,
                    batch_size=5,
                    demo=True,
                )
            )
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["events"], 36)
            self.assertIn("privacy_note", report)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Score fictional audit events with a CPU worker pool.")
    parser.add_argument("--input", default="generated/month06-cpu-worker-pool/events.json")
    parser.add_argument("--output", default="generated/month06-cpu-worker-pool/report.json")
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--demo", action="store_true", help="create a fictional local input file first")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["capstone-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return
    output = run_app(args)
    print(f"Wrote privacy-safe report to {output}")


if __name__ == "__main__":
    main()
```

Run examples:

```powershell
python 06-cpu-worker-pool-capstone.py --demo
python 06-cpu-worker-pool-capstone.py --test
```

## ⚠️ Common Mistakes

- Testing only the happy path and never checking invalid input.
- Letting workers write the same output file.
- Including raw private event notes in a report.
- Using live security logs or company files in a practice capstone.
- Treating worker-count tuning as more important than correctness.

## 💡 Reminder

Use fictional fixtures until the tool is reviewed, permissioned, and appropriate for real data.

## 🧼 Clean-Code Lens

- Keep parsing, scoring, batching, reporting, and CLI code separate.
- Make worker inputs and outputs dataclasses.
- Use one parent-owned report writer.
- Keep tests deterministic and local.
- Default to conservative worker counts and explicit batch sizes.

## 🧪 Practice Tasks

1. Add a new fictional event category and decide its scoring bonus.
2. Add one test for an invalid input JSON shape.
3. Change the default batch size and explain the tradeoff.
4. Add a `generated_at` field to the report without breaking deterministic tests.
5. Write a short README note warning against real private data in practice files.

## ✅ Knowledge Check

1. Why does the capstone keep workers away from final report writing?
2. What makes `AuditEvent` and `BatchResult` useful process-pool boundaries?
3. Why does `--test` use local deterministic data instead of live systems?
4. What does `choose_workers()` protect against?
5. Why is the privacy note part of the report?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: parent orchestration, picklable dataclasses, deterministic tests
  WATCH: worker count limits, privacy-safe summary output
END

PRACTICE
BEGIN
  EXTEND: fictional categories, validation tests, report metadata
  KEEP: local files, no live systems, no raw private data
  VERIFY: --test passes after each change
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `ProcessPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#processpoolexecutor)
- [Official Python 3.14 documentation: `multiprocessing` programming guidelines](https://docs.python.org/3.14/library/multiprocessing.html#programming-guidelines)
- [Official Python 3.14 documentation: `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A useful multiprocessing tool is mostly careful boundaries.
- Workers should compute independently and return structured summaries.
- Deterministic local tests protect correctness before anyone thinks about real data.

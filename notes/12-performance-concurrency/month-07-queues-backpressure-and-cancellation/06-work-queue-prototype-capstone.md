# Work Queue Prototype Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a bounded local work queue prototype.
- Process fictional support tickets with worker threads.
- Apply backpressure, cooperative cancellation, retries, and dead-letter reporting.
- Write a privacy-safe JSON report under `generated/`.
- Run deterministic tests with an explicit `--test` mode.

## 🧠 Layman Explanation

This capstone is a small support desk. Tickets arrive at the front counter, the counter has limited space, workers take tickets one by one, failed tickets can be retried, and tickets that still fail go into a review tray. At the end, the manager writes a summary report.

> Key mental model: a reliable queue system makes every task end in one visible state: completed, rejected, cancelled, or needs review.

The goal is not to build a production job system. The goal is to practice the core mechanics safely: bounded intake, worker loops, task tracking, stop signals, retry limits, and evidence-preserving output.

## 🌍 Why This Matters

Queue systems are everywhere in backend engineering, automation, data processing, test infrastructure, and desktop applications. Job-market-ready developers need to know the difference between "it worked once" and "it has a clear overload, failure, and shutdown story."

| Capstone Boundary | Design Choice | Professional Reason |
|---|---|---|
| Data | Fictional local support tickets | Avoids private or live-system data |
| Intake | Bounded `Queue(maxsize=...)` | Makes overload visible |
| Workers | Threaded consumers | Practices producer-consumer coordination |
| Cancellation | `threading.Event` plus sentinels | Stops cleanly without killing threads |
| Failures | Retry limit plus dead-letter records | Keeps evidence for review |
| Verification | `--test` mode | Makes behavior repeatable |

## 📚 Concept Walkthrough

| Component | Responsibility | Review Question |
|---|---|---|
| `SupportTicket` | Validated work item | Does it avoid real private data? |
| `WorkResult` | Visible final state | Can a report explain every task? |
| Intake | Enqueue within capacity | What happens when the queue is full? |
| Worker | Process one item at a time | Does it always call `task_done()`? |
| Reporter | Write one JSON summary | Does it avoid raw sensitive message text? |
| Tests | Prove expected states | Are checks deterministic and local? |

Use this shape when you need a teaching prototype. A production system would add durable storage, observability, authentication, permissions, deployment shutdown hooks, and stricter data-retention rules.

## 💻 Code Example

Save this as a standalone script when you practice. The default run writes a local report under `generated/month07-work-queue/`. Use `--test` for deterministic checks.

```python
from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from queue import Full, Queue
from threading import Event, Lock, Thread
from time import sleep
from typing import Literal


@dataclass(frozen=True)
class SupportTicket:
    ticket_id: str
    priority: int
    category: str
    message: str
    fail_mode: Literal["never", "once", "always"] = "never"


@dataclass(frozen=True)
class WorkResult:
    ticket_id: str
    status: str
    attempts: int
    detail: str


@dataclass(frozen=True)
class WorkItem:
    ticket: SupportTicket
    attempt: int = 1


STOP = object()


class ResultStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._rows: list[WorkResult] = []

    def add(self, result: WorkResult) -> None:
        with self._lock:
            self._rows.append(result)

    def rows(self) -> list[WorkResult]:
        with self._lock:
            return list(self._rows)


def validate_ticket(raw: dict[str, object]) -> SupportTicket:
    ticket_id = str(raw.get("ticket_id", "")).strip()
    category = str(raw.get("category", "")).strip().lower()
    message = str(raw.get("message", "")).strip()
    priority = raw.get("priority")
    fail_mode = str(raw.get("fail_mode", "never")).strip().lower()

    if not ticket_id or not category or not message:
        raise ValueError("ticket_id, category, and message are required")
    if not isinstance(priority, int) or priority < 1:
        raise ValueError(f"{ticket_id} has invalid priority")
    if fail_mode not in {"never", "once", "always"}:
        raise ValueError(f"{ticket_id} has invalid fail_mode")
    return SupportTicket(ticket_id, priority, category, message, fail_mode)  # type: ignore[arg-type]


def process_ticket(item: WorkItem) -> WorkResult:
    ticket = item.ticket
    sleep(0.005)
    if ticket.fail_mode == "always":
        raise RuntimeError("fictional permanent processing failure")
    if ticket.fail_mode == "once" and item.attempt == 1:
        raise RuntimeError("fictional temporary processing failure")
    detail = f"{ticket.category} ticket reviewed without storing message text"
    return WorkResult(ticket.ticket_id, "completed", item.attempt, detail)


def worker(
    work_queue: Queue[WorkItem | object],
    results: ResultStore,
    stop_event: Event,
    max_attempts: int,
) -> None:
    while not stop_event.is_set():
        item = work_queue.get()
        try:
            if item is STOP:
                return
            assert isinstance(item, WorkItem)
            try:
                results.add(process_ticket(item))
            except RuntimeError as error:
                if item.attempt >= max_attempts:
                    results.add(WorkResult(item.ticket.ticket_id, "dead-letter", item.attempt, str(error)))
                else:
                    work_queue.put(WorkItem(item.ticket, item.attempt + 1))
        finally:
            work_queue.task_done()


def submit_tickets(
    queue: Queue[WorkItem | object],
    tickets: list[SupportTicket],
    timeout: float,
) -> list[WorkResult]:
    rejected: list[WorkResult] = []
    for ticket in sorted(tickets, key=lambda candidate: (candidate.priority, candidate.ticket_id)):
        try:
            queue.put(WorkItem(ticket), timeout=timeout)
        except Full:
            rejected.append(WorkResult(ticket.ticket_id, "rejected", 0, "queue capacity reached"))
    return rejected


def run_queue(tickets: list[SupportTicket], workers: int, capacity: int, max_attempts: int) -> list[WorkResult]:
    if workers < 1:
        raise ValueError("workers must be at least 1")
    if capacity < 1:
        raise ValueError("capacity must be at least 1")
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    work_queue: Queue[WorkItem | object] = Queue(maxsize=capacity)
    results = ResultStore()
    stop_event = Event()
    threads = [
        Thread(target=worker, args=(work_queue, results, stop_event, max_attempts), name=f"queue-worker-{index}")
        for index in range(workers)
    ]
    for thread in threads:
        thread.start()

    for rejected in submit_tickets(work_queue, tickets, timeout=0.01):
        results.add(rejected)

    work_queue.join()
    for _ in threads:
        work_queue.put(STOP)

    work_queue.join()
    stop_event.set()
    for thread in threads:
        thread.join(timeout=1)

    return sorted(results.rows(), key=lambda result: (result.ticket_id, result.status))


def build_report(results: list[WorkResult]) -> dict[str, object]:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1
    return {
        "summary": counts,
        "results": [asdict(result) for result in results],
        "privacy_note": "Report stores ticket ids, statuses, attempts, and safe details only.",
    }


def write_demo_input(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    records = [
        {"ticket_id": "Q-001", "priority": 1, "category": "account", "message": "Password reset failed"},
        {"ticket_id": "Q-002", "priority": 2, "category": "performance", "message": "Dashboard is slow", "fail_mode": "once"},
        {"ticket_id": "Q-003", "priority": 3, "category": "billing", "message": "Invoice question"},
        {"ticket_id": "Q-004", "priority": 2, "category": "ops", "message": "Bad fixture", "fail_mode": "always"},
    ]
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")


def load_tickets(path: Path) -> list[SupportTicket]:
    records = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("input JSON must contain a list of tickets")
    return [validate_ticket(record) for record in records]


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def run_app(args: argparse.Namespace) -> Path:
    input_path = Path(args.input)
    output_path = Path(args.output)
    if args.demo:
        write_demo_input(input_path)
    tickets = load_tickets(input_path)
    results = run_queue(tickets, workers=args.workers, capacity=args.capacity, max_attempts=args.max_attempts)
    write_report(output_path, build_report(results))
    return output_path


class WorkQueueTests(unittest.TestCase):
    def test_validate_ticket_rejects_bad_priority(self) -> None:
        with self.assertRaises(ValueError):
            validate_ticket({"ticket_id": "Q-X", "priority": 0, "category": "ops", "message": "bad"})

    def test_success_and_retry_are_reported(self) -> None:
        tickets = [
            SupportTicket("Q-001", 1, "account", "ok"),
            SupportTicket("Q-002", 2, "ops", "temporary", "once"),
        ]
        results = run_queue(tickets, workers=1, capacity=3, max_attempts=2)
        statuses = {result.ticket_id: (result.status, result.attempts) for result in results}
        self.assertEqual(statuses["Q-001"], ("completed", 1))
        self.assertEqual(statuses["Q-002"], ("completed", 2))

    def test_permanent_failure_becomes_dead_letter(self) -> None:
        tickets = [SupportTicket("Q-003", 1, "ops", "always bad", "always")]
        results = run_queue(tickets, workers=1, capacity=2, max_attempts=2)
        self.assertEqual(results[0].status, "dead-letter")
        self.assertEqual(results[0].attempts, 2)

    def test_report_counts_statuses(self) -> None:
        report = build_report(
            [
                WorkResult("Q-001", "completed", 1, "done"),
                WorkResult("Q-002", "dead-letter", 2, "failed"),
            ]
        )
        self.assertEqual(report["summary"], {"completed": 1, "dead-letter": 1})
        self.assertIn("privacy_note", report)

    def test_app_writes_report(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            output = run_app(
                argparse.Namespace(
                    input=base / "tickets.json",
                    output=base / "report.json",
                    demo=True,
                    workers=1,
                    capacity=8,
                    max_attempts=2,
                )
            )
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["completed"], 3)
            self.assertEqual(report["summary"]["dead-letter"], 1)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a local support-ticket work queue prototype.")
    parser.add_argument("--input", default="generated/month07-work-queue/tickets.json")
    parser.add_argument("--output", default="generated/month07-work-queue/report.json")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--capacity", type=int, default=8)
    parser.add_argument("--max-attempts", type=int, default=2)
    parser.add_argument("--demo", action="store_true", help="create fictional local input first")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["work-queue-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return
    output = run_app(args)
    print(f"Wrote privacy-safe queue report to {output}")


if __name__ == "__main__":
    main()
```

Run examples:

```powershell
python 06-work-queue-prototype-capstone.py --demo
python 06-work-queue-prototype-capstone.py --test
```

## ⚠️ Common Mistakes

- Treating the queue as durable storage when it only lives in memory.
- Letting failed tasks disappear after an exception.
- Retrying forever or retrying without an attempt count.
- Sending stop signals before accepted work has been enqueued.
- Writing raw ticket messages into a report that could be shared.
- Calling this production-ready without persistence, permissions, observability, and deployment shutdown handling.

## 💡 Reminder

A queue prototype is ready for a portfolio only when every ticket has a visible final state and tests prove the important paths.

## 🧼 Clean-Code Lens

- Keep validation, processing, queue orchestration, and reporting separate.
- Use small dataclasses at system boundaries.
- Keep worker loops predictable and protected by `finally`.
- Prefer bounded queues and explicit rejection over hidden memory growth.
- Keep reports privacy-safe and local.

## 🧪 Practice Tasks

1. Add a `cancelled` status for tickets skipped after a stop request.
2. Add a `--capacity 1` demo and explain which outcomes you expect.
3. Add a test proving `max_attempts=1` sends an `always` failure directly to dead letter.
4. Write a short operations note explaining why the queue is not durable.
5. Add a `worker_count` field to the report summary.

## ✅ Knowledge Check

1. Why does the capstone use a bounded queue?
2. Why does each failed ticket keep an attempt count?
3. Why are raw ticket messages excluded from the report?
4. What does `work_queue.join()` prove?
5. What would need to change before adapting this pattern to real production jobs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: backpressure, retry evidence, privacy-safe reporting
  WATCH: task_done and join, durable storage, observability, permissions
END

PRACTICE
BEGIN
  EXTEND: cancelled status, capacity scenarios, direct dead-letter test
  KEEP: local files, deterministic checks, no raw private messages
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `queue`](https://docs.python.org/3.14/library/queue.html)
- [Official Python 3.14 documentation: `threading.Event`](https://docs.python.org/3.14/library/threading.html#event-objects)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: `argparse`](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- Bounded queues make overload visible instead of silently growing forever.
- Cooperative shutdown and retry limits make queue behavior reviewable.
- A professional queue prototype records every final state and proves it with deterministic tests.

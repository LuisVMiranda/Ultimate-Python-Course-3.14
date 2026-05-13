# Efficient Concurrent Toolkit Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local concurrent toolkit that integrates prior performance concepts.
- Use async tasks, bounded thread queues, caching, generated reports, and tests in one coherent program.
- Keep fixture data fictional and generated artifacts contained.
- Write a benchmark and review payload without claiming production performance.
- Explain the toolkit as portfolio evidence.

## 🧠 Layman Explanation

This capstone is the final project room where all the tools are on the wall. You do not use every tool at once just to show you own it. You pick the tools that fit the job, put them back safely, and leave a clear work order for the reviewer.

> Key mental model: the best concurrency capstone is not the busiest one; it is the one whose tradeoffs are easiest to inspect.

## 🌍 Why This Matters

Real Python performance work usually combines correctness, safety, measurement, and communication. A concurrent toolkit that cannot be tested, reviewed, or safely published is not job-ready evidence. This capstone makes those concerns explicit.

| Capstone Piece | Technique | Professional Skill |
|---|---|---|
| Fixture builder | Local fictional data | Privacy-safe demos |
| Validator | Sequential checks | Fail fast before concurrency |
| Enrichment | `asyncio.TaskGroup` | Structured I/O-style waiting |
| Report preparation | Bounded `queue.Queue` and threads | Backpressure and worker handoff |
| Summary cache | `functools.lru_cache` | Avoid repeated pure calculations |
| Benchmark report | `perf_counter_ns()` samples | Evidence with limits |
| Tests | `unittest` and async tests | Deterministic confidence |

## 📚 Concept Walkthrough

The toolkit follows this workflow:

1. Build fictional support tickets.
2. Validate every record.
3. Summarize ticket counts with a cacheable pure function.
4. Enrich tickets asynchronously against a fake in-memory service.
5. Prepare report lines with a bounded worker queue.
6. Collect repeated timing samples for the full pipeline.
7. Write a JSON report under `generated/month12-concurrent-toolkit/`.
8. Run deterministic tests with `--test`.

No part of the program calls the network, executes shell commands, reads secrets, scans user folders, or uses private production data.

## 💻 Code Example: Complete Capstone

Save this as `efficient_concurrent_toolkit.py`. Run the demo with `python efficient_concurrent_toolkit.py`. Run tests with `python efficient_concurrent_toolkit.py --test`.

```python
from __future__ import annotations

import argparse
import asyncio
import json
import queue
import threading
import unittest
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import Callable


ALLOWED_STATUSES = ("new", "triaged", "waiting", "resolved")
ALLOWED_PRIORITIES = ("low", "normal", "high")
ALLOWED_TEAMS = ("platform", "billing", "support")
SENTINEL = object()


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    priority: str
    team: str


@dataclass(frozen=True)
class EnrichedTicket:
    ticket_id: str
    status: str
    priority: str
    team: str
    urgency_score: int
    routing_hint: str


@dataclass(frozen=True)
class ToolkitReport:
    ticket_count: int
    summary_by_team: dict[str, int]
    summary_by_status: dict[str, int]
    prepared_lines: tuple[str, ...]
    samples_ns: tuple[int, ...]
    median_ns: float
    decision: str
    limitations: tuple[str, ...]
    privacy_note: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    tickets = [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=ALLOWED_STATUSES[number % len(ALLOWED_STATUSES)],
            priority=ALLOWED_PRIORITIES[number % len(ALLOWED_PRIORITIES)],
            team=ALLOWED_TEAMS[number % len(ALLOWED_TEAMS)],
        )
        for number in range(count)
    ]
    validate_tickets(tickets)
    return tickets


def validate_ticket(ticket: Ticket) -> None:
    if not ticket.ticket_id.startswith("TICKET-"):
        raise ValueError("ticket_id must use the fictional TICKET- prefix")
    if ticket.status not in ALLOWED_STATUSES:
        raise ValueError(f"unsupported status: {ticket.status}")
    if ticket.priority not in ALLOWED_PRIORITIES:
        raise ValueError(f"unsupported priority: {ticket.priority}")
    if ticket.team not in ALLOWED_TEAMS:
        raise ValueError(f"unsupported team: {ticket.team}")


def validate_tickets(tickets: list[Ticket]) -> None:
    if not tickets:
        raise ValueError("at least one ticket is required")
    for ticket in tickets:
        validate_ticket(ticket)


def summary_key(tickets: list[Ticket]) -> tuple[tuple[str, str], ...]:
    return tuple((ticket.team, ticket.status) for ticket in tickets)


@lru_cache(maxsize=32)
def cached_summaries(key: tuple[tuple[str, str], ...]) -> tuple[tuple[tuple[str, int], ...], tuple[tuple[str, int], ...]]:
    by_team: dict[str, int] = {}
    by_status: dict[str, int] = {}
    for team, status in key:
        by_team[team] = by_team.get(team, 0) + 1
        by_status[status] = by_status.get(status, 0) + 1
    return tuple(sorted(by_team.items())), tuple(sorted(by_status.items()))


def summarize_tickets(tickets: list[Ticket]) -> tuple[dict[str, int], dict[str, int]]:
    by_team_items, by_status_items = cached_summaries(summary_key(tickets))
    return dict(by_team_items), dict(by_status_items)


async def fake_enrichment_service(ticket: Ticket) -> EnrichedTicket:
    await asyncio.sleep(0)
    priority_scores = {"low": 1, "normal": 2, "high": 3}
    routing_hint = f"{ticket.team}-{ticket.status}"
    return EnrichedTicket(
        ticket_id=ticket.ticket_id,
        status=ticket.status,
        priority=ticket.priority,
        team=ticket.team,
        urgency_score=priority_scores[ticket.priority],
        routing_hint=routing_hint,
    )


async def enrich_tickets(tickets: list[Ticket], *, timeout_seconds: float = 2.0) -> tuple[EnrichedTicket, ...]:
    async def enrich_one(ticket: Ticket) -> EnrichedTicket:
        return await asyncio.wait_for(fake_enrichment_service(ticket), timeout=timeout_seconds)

    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(enrich_one(ticket)) for ticket in tickets]
    return tuple(task.result() for task in tasks)


def prepare_report_lines(enriched: tuple[EnrichedTicket, ...], *, worker_count: int = 3) -> tuple[str, ...]:
    if worker_count <= 0:
        raise ValueError("worker_count must be positive")
    work_queue: queue.Queue[EnrichedTicket | object] = queue.Queue(maxsize=worker_count * 2)
    output: list[str] = []
    output_lock = threading.Lock()

    def worker() -> None:
        while True:
            item = work_queue.get()
            try:
                if item is SENTINEL:
                    return
                assert isinstance(item, EnrichedTicket)
                line = f"{item.ticket_id}|{item.team}|{item.priority}|score={item.urgency_score}|route={item.routing_hint}"
                with output_lock:
                    output.append(line)
            finally:
                work_queue.task_done()

    threads = [threading.Thread(target=worker, name=f"report-worker-{number}") for number in range(worker_count)]
    for thread in threads:
        thread.start()
    for ticket in enriched:
        work_queue.put(ticket)
    for _ in threads:
        work_queue.put(SENTINEL)
    work_queue.join()
    for thread in threads:
        thread.join()
    return tuple(sorted(output))


def safe_generated_output(path: Path) -> Path:
    generated_root = Path("generated").resolve()
    resolved = path.resolve()
    if resolved != generated_root and generated_root not in resolved.parents:
        raise ValueError("output path must stay under generated/")
    return resolved


def time_operation(operation: Callable[[], object], loops: int) -> int:
    if loops <= 0:
        raise ValueError("loops must be positive")
    started_ns = perf_counter_ns()
    for _ in range(loops):
        operation()
    return (perf_counter_ns() - started_ns) // loops


def collect_samples(operation: Callable[[], object], *, repetitions: int, loops: int) -> tuple[int, ...]:
    if repetitions <= 0:
        raise ValueError("repetitions must be positive")
    return tuple(time_operation(operation, loops) for _ in range(repetitions))


def decide(samples_ns: tuple[int, ...]) -> str:
    if not samples_ns:
        raise ValueError("samples are required")
    best = min(samples_ns)
    worst = max(samples_ns)
    spread_percent = ((worst - best) / best) * 100 if best else 0.0
    return "inconclusive" if spread_percent > 60.0 else "reviewable"


def build_report(tickets: list[Ticket], samples_ns: tuple[int, ...]) -> ToolkitReport:
    validate_tickets(tickets)
    by_team, by_status = summarize_tickets(tickets)
    enriched = asyncio.run(enrich_tickets(tickets))
    prepared_lines = prepare_report_lines(enriched)
    if len(prepared_lines) != len(tickets):
        raise AssertionError("prepared report line count does not match ticket count")
    return ToolkitReport(
        ticket_count=len(tickets),
        summary_by_team=by_team,
        summary_by_status=by_status,
        prepared_lines=prepared_lines[:10],
        samples_ns=samples_ns,
        median_ns=median(samples_ns),
        decision=decide(samples_ns),
        limitations=(
            "Uses fictional local records only.",
            "Async enrichment is a deterministic fake service, not a live network dependency.",
            "Local timing samples do not prove production performance.",
        ),
        privacy_note="No secrets, private records, live URLs, shell commands, or user-folder scans are used.",
    )


def write_report(path: Path, report: ToolkitReport) -> Path:
    output_path = safe_generated_output(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return output_path


def run_pipeline(count: int) -> ToolkitReport:
    tickets = build_tickets(count)

    def operation() -> object:
        by_team, by_status = summarize_tickets(tickets)
        return by_team, by_status

    samples = collect_samples(operation, repetitions=5, loops=50)
    return build_report(tickets, samples)


def run_demo(output: Path, count: int) -> Path:
    report = run_pipeline(count)
    return write_report(output, report)


class ToolkitTests(unittest.TestCase):
    def test_build_tickets_rejects_invalid_count(self) -> None:
        with self.assertRaises(ValueError):
            build_tickets(0)

    def test_validate_ticket_rejects_unknown_status(self) -> None:
        with self.assertRaises(ValueError):
            validate_ticket(Ticket("TICKET-00001", "closed", "low", "support"))

    def test_summarize_tickets_counts_team_and_status(self) -> None:
        tickets = build_tickets(6)
        by_team, by_status = summarize_tickets(tickets)
        self.assertEqual(sum(by_team.values()), 6)
        self.assertEqual(sum(by_status.values()), 6)

    def test_prepare_report_lines_handles_every_ticket(self) -> None:
        enriched = tuple(
            EnrichedTicket(f"TICKET-{number:05d}", "new", "high", "support", 3, "support-new")
            for number in range(5)
        )
        lines = prepare_report_lines(enriched, worker_count=2)
        self.assertEqual(len(lines), 5)
        self.assertTrue(all("score=3" in line for line in lines))

    def test_safe_generated_output_rejects_parent_escape(self) -> None:
        with self.assertRaises(ValueError):
            safe_generated_output(Path("../month12-report.json"))

    def test_decide_marks_noisy_samples_inconclusive(self) -> None:
        self.assertEqual(decide((100, 180, 110, 190, 120)), "inconclusive")

    def test_write_report_contains_privacy_note(self) -> None:
        output = Path("generated/month12-concurrent-toolkit/test-report.json")
        if output.exists():
            output.unlink()
        report = build_report(build_tickets(4), (100, 101, 102, 103, 104))
        written = write_report(output, report)
        payload = json.loads(written.read_text(encoding="utf-8"))
        self.assertIn("privacy_note", payload)
        self.assertEqual(payload["ticket_count"], 4)


class AsyncToolkitTests(unittest.IsolatedAsyncioTestCase):
    async def test_enrich_tickets_returns_one_result_per_ticket(self) -> None:
        tickets = build_tickets(3)
        enriched = await enrich_tickets(tickets)
        self.assertEqual(len(enriched), 3)
        self.assertEqual(enriched[0].ticket_id, "TICKET-00000")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a local concurrent toolkit report for fictional support tickets.")
    parser.add_argument("--output", default="generated/month12-concurrent-toolkit/report.json")
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["efficient-concurrent-toolkit-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return
    output = run_demo(Path(args.output), args.count)
    print(f"Wrote concurrent toolkit report to {output}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating the fake enrichment service as proof of real network performance.
- Adding multiprocessing or subinterpreters without a measured CPU-bound need.
- Writing all report lines from worker threads without a lock or queue discipline.
- Caching data that depends on hidden permissions or private identity.
- Publishing benchmark reports without limitation notes.

## 💡 Reminder

This capstone is portfolio evidence because it shows judgment: scoped data, explicit execution models, tests, benchmark samples, safety boundaries, and honest limitations.

## 🧼 Clean-Code Lens

- Keep validation, enrichment, queue preparation, caching, benchmarking, and writing separate.
- Use `TaskGroup` for structured async work.
- Use a bounded queue for thread handoff.
- Use a lock only around the shared output list.
- Keep cache keys derived from explicit fixture fields.
- Test behavior with deterministic assertions.

## 🧪 Practice Tasks

1. Add a command-line option for worker count and validate it.
2. Add a `sample_spread_percent` field to `ToolkitReport`.
3. Add a test that proves unsupported teams are rejected.
4. Add a portfolio summary paragraph to the JSON report.
5. Explain why the toolkit does not use live HTTP requests.

## ✅ Knowledge Check

1. Why does the capstone validate tickets before async enrichment?
2. What does the bounded queue teach?
3. Why is the summary cache safe in this example?
4. Why does the report include only the first ten prepared lines?
5. Why is `decision` allowed to be `inconclusive`?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: fail early, backpressure handoff, explicit fixture key, small publishable artifact, noisy timing honesty
  WATCH: portfolio evidence favors safe boundaries over dramatic claims
END

PRACTICE
BEGIN
  ADD: worker_count option, spread field, team rejection test, portfolio summary, no-live-network rationale
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `asyncio.TaskGroup`](https://docs.python.org/3.14/library/asyncio-task.html#task-groups)
- [Official Python 3.14 documentation: `queue`](https://docs.python.org/3.14/library/queue.html)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)
- [Official Python 3.14 documentation: `functools.lru_cache`](https://docs.python.org/3.14/library/functools.html#functools.lru_cache)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: `time.perf_counter_ns()`](https://docs.python.org/3.14/library/time.html#time.perf_counter_ns)

## 🧭 Takeaways

- The final toolkit integrates prior performance concepts into one reviewable program.
- Safe fixture data and generated output boundaries matter as much as speed.
- Correctness tests should be deterministic.
- Benchmark reports need limitations and privacy notes.
- A strong portfolio capstone explains tradeoffs clearly.

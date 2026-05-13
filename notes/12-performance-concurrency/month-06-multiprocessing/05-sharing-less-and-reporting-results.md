# Sharing Less and Reporting Results

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why shared state is harder across processes.
- Return result objects instead of mutating shared data.
- Build a privacy-aware result summary in the parent process.
- Identify when shared memory or managers are advanced tools, not defaults.

## 🧠 Layman Explanation

Separate processes are like separate offices. If every office keeps editing the same whiteboard through a video call, the work becomes slow and confusing. It is often cleaner for each office to finish its assigned form and send the form back to the coordinator.

> Key mental model: process workers should usually return facts, not fight over shared memory.

Python provides queues, pipes, shared memory, locks, and managers for cross-process coordination. Those tools are useful, but they add complexity. Beginners should first master a simpler pattern: send each worker a compact job, let it compute independently, and combine returned results in the parent process.

## 🌍 Why This Matters

Performance work often fails because the optimization creates correctness bugs. Shared counters, shared lists, and shared log files can introduce race conditions, corrupted output, or confusing ordering. Returning structured summaries is slower than some specialized shared-memory designs, but it is usually safer and easier to test.

| Design | Risk | Safer Beginner Alternative |
|---|---|---|
| Shared counter | Race conditions or lock contention | Return per-job counts and sum in parent. |
| Shared list | Ordering confusion and synchronization cost | Return one result object per job. |
| Worker writes final report | File collisions and partial output | Parent writes one report after collecting results. |
| Manager dictionary | Slower proxy operations | Use manager only when shared mutation is truly needed. |
| Raw shared memory | Complex lifecycle | Learn after process-pool basics are solid. |

## 📚 Concept Walkthrough

| Term | Meaning | Practical Use |
|---|---|---|
| Shared state | Data multiple workers can read or write. | Harder to reason about safely. |
| Aggregation | Combining worker results in the parent. | Safer final totals and reports. |
| Proxy object | Object controlled through a manager process. | Flexible but slower than local data. |
| Privacy-safe report | Output that avoids secrets and raw private data. | Safer logs and artifacts. |

## 💻 Code Example

This example checks fictional account-event batches and returns summaries. It does not send raw event notes to the final report.

```python
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from os import process_cpu_count


@dataclass(frozen=True)
class EventBatch:
    batch_id: str
    event_codes: tuple[str, ...]


@dataclass(frozen=True)
class BatchSummary:
    batch_id: str
    total_events: int
    high_priority_events: int


def summarize_batch(batch: EventBatch) -> BatchSummary:
    high_priority = sum(1 for code in batch.event_codes if code.startswith("HIGH"))
    return BatchSummary(
        batch_id=batch.batch_id,
        total_events=len(batch.event_codes),
        high_priority_events=high_priority,
    )


def build_batches() -> list[EventBatch]:
    return [
        EventBatch("window-a", ("LOW_LOGIN", "HIGH_EXPORT", "LOW_VIEW")),
        EventBatch("window-b", ("HIGH_DELETE", "HIGH_TOKEN_RESET", "LOW_VIEW")),
        EventBatch("window-c", ("LOW_LOGIN", "LOW_VIEW")),
    ]


def combine_summaries(summaries: list[BatchSummary]) -> dict[str, int]:
    return {
        "batches": len(summaries),
        "events": sum(summary.total_events for summary in summaries),
        "high_priority": sum(summary.high_priority_events for summary in summaries),
    }


def main() -> None:
    workers = min(4, process_cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=workers) as executor:
        summaries = list(executor.map(summarize_batch, build_batches()))

    totals = combine_summaries(summaries)
    print(totals)


if __name__ == "__main__":
    main()
```

This structure makes testing easier. You can test `summarize_batch()` without a process pool, test `combine_summaries()` without concurrency, and then run one integration check with the pool.

## ⚠️ Common Mistakes

- Using a shared list because returning results feels too simple.
- Letting every worker write to the same output file.
- Logging raw private records from inside workers.
- Using a manager object for every small update.
- Forgetting that locks reduce parallel benefit when workers spend time waiting.

## 💡 Reminder

The parent process should usually own the final report, final file write, and final user-facing message.

## 🧼 Clean-Code Lens

- Return small dataclasses from workers.
- Aggregate in ordinary single-process code.
- Keep raw private data out of reports and logs.
- Test worker logic and aggregation separately.
- Reach for shared state only after you can explain the lifecycle and locking plan.

## 🧪 Practice Tasks

1. Add a `medium_priority_events` field to `BatchSummary`.
2. Update `combine_summaries()` to include the new field.
3. Explain why the final report does not include every raw event code.
4. Write a test idea for `combine_summaries()` that does not require a process pool.

## ✅ Knowledge Check

1. Why is shared mutable state harder with processes?
2. What is the benefit of returning one result object per job?
3. Why should the parent process write the final report?
4. When might a manager or shared memory be justified?
5. What privacy risk can worker logs introduce?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: isolation, locks, aggregation, report ownership, privacy
  WATCH: shared state can reduce both correctness and speed
END

PRACTICE
BEGIN
  EXTEND: summary dataclass and parent aggregation
  TEST: pure functions before process integration
  REDACT: raw event details from final report
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: sharing state between processes](https://docs.python.org/3.14/library/multiprocessing.html#sharing-state-between-processes)
- [Official Python 3.14 documentation: exchanging objects between processes](https://docs.python.org/3.14/library/multiprocessing.html#exchanging-objects-between-processes)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Process isolation is a feature, not only an inconvenience.
- Returning structured summaries keeps worker behavior testable.
- Privacy-safe reporting belongs at the orchestration boundary.


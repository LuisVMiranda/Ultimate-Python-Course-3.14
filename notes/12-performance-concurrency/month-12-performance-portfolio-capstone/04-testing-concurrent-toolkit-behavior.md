# Testing Concurrent Toolkit Behavior

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test concurrent toolkit logic without depending on exact timing.
- Separate deterministic correctness checks from performance measurements.
- Verify queue handoff, cache behavior, and async enrichment safely.
- Explain what a capstone test suite should prove to a reviewer.

## 🧠 Layman Explanation

Testing concurrent code is like checking a busy workshop. You do not only ask whether the workshop finished quickly. You check whether every item was received, handled once, placed in the right bin, and reported without losing anything.

> Key mental model: concurrent tests should prove coordination and correctness before they talk about speed.

## 🌍 Why This Matters

Threaded, async, and queued programs can fail in ways that simple scripts do not. Work can be dropped, processed twice, cancelled incorrectly, or hidden behind a race condition. A portfolio capstone needs tests that make those risks visible.

| Behavior | Test Strategy | Avoid |
|---|---|---|
| Validation | Fixed good and bad records | Random private inputs |
| Async enrichment | Fake service with deterministic result | Live network calls |
| Queue processing | Count all processed items | Sleeping and hoping |
| Cache use | Repeat same pure input | Caching hidden mutable state |
| Report writing | Inspect JSON fields | Comparing exact machine timings |

## 📚 Concept Walkthrough

The final capstone should include tests for:

1. Invalid input rejection.
2. Summary correctness.
3. Async enrichment returning one result per ticket.
4. Worker queue output covering every enriched record.
5. Generated output path rejection.
6. Report payload safety.

When a test involves concurrency, prefer deterministic completion rules: `queue.join()`, awaited tasks, fixed fake data, and explicit sentinels. Avoid tests that pass only because a sleep happened to be long enough.

## 💻 Code Example

```python
from __future__ import annotations

import asyncio
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    priority: str


async def enrich_ticket(ticket: Ticket) -> tuple[str, int]:
    await asyncio.sleep(0)
    score_by_priority = {"low": 1, "normal": 2, "high": 3}
    return ticket.ticket_id, score_by_priority[ticket.priority]


async def enrich_all(tickets: tuple[Ticket, ...]) -> tuple[tuple[str, int], ...]:
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(enrich_ticket(ticket)) for ticket in tickets]
    return tuple(task.result() for task in tasks)


class AsyncEnrichmentTests(unittest.IsolatedAsyncioTestCase):
    async def test_enriches_every_ticket(self) -> None:
        tickets = (
            Ticket("TICKET-0001", "low"),
            Ticket("TICKET-0002", "high"),
        )
        enriched = await enrich_all(tickets)
        self.assertEqual(enriched, (("TICKET-0001", 1), ("TICKET-0002", 3)))


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Asserting that concurrent work always finishes in a specific number of milliseconds.
- Testing against live services because the fake service feels too simple.
- Forgetting to test invalid records.
- Starting worker threads without a reliable stop signal.
- Letting test output write to uncontrolled locations.

## 💡 Reminder

Correctness tests should still pass on a slow laptop, a busy CI runner, and a future Python patch release.

## 🧼 Clean-Code Lens

- Use `unittest.IsolatedAsyncioTestCase` for async behavior.
- Keep fake services deterministic.
- Test queue completion with `join()` or an equivalent completion signal.
- Validate path safety with explicit rejection tests.
- Keep benchmark comparisons out of unit tests unless the timing values are fixed samples.

## 🧪 Practice Tasks

1. Add a test for unsupported priority values.
2. Add a fake timeout path and describe how it should be reported.
3. Test that repeated summary inputs return identical results.
4. Write a test idea for a queue worker that drops an item.
5. Explain why exact timing assertions are fragile.

## ✅ Knowledge Check

1. Why should correctness tests avoid exact duration assertions?
2. What does `IsolatedAsyncioTestCase` help test?
3. Why should fake services be deterministic?
4. How can queue tests prove that all work finished?
5. Why should generated output paths be tested?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: machine noise, async test method, repeatable fake, completion signal, artifact boundary
  WATCH: timing belongs in benchmark evidence, not brittle correctness assertions
END

PRACTICE
BEGIN
  ADD: invalid priority, timeout status, repeated input, dropped-item check, timing caveat
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: `asyncio` tasks and TaskGroup](https://docs.python.org/3.14/library/asyncio-task.html)
- [Official Python 3.14 documentation: `queue`](https://docs.python.org/3.14/library/queue.html)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)

## 🧭 Takeaways

- Test coordination before speed.
- Use deterministic fake services.
- Avoid sleeps as proof.
- Keep timing evidence separate from correctness tests.
- A good capstone test suite explains professional risk.

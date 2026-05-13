# Month 04: Async Mental Models

## 🎯 Month Goal

By the end of this month, you will be able to explain how `asyncio` runs cooperative I/O work, write small coroutine-based programs, protect async tasks with timeouts and cancellation cleanup, group tasks safely, test async code with fake transports, and build a local async URL checker capstone without probing live services.

This month is not about making Python magically faster. It is about learning when one thread can keep many waiting tasks organized. The professional habit is to use async for I/O-bound workflows, measure before claiming a win, and keep every boundary timeout-aware and testable.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Event-loop mental model | Explain concurrency versus parallelism and run a coroutine with `asyncio.run()`. |
| 2 | Coroutines and tasks | Schedule multiple waiting operations while keeping results readable. |
| 3 | Timeouts, cancellation, and grouped tasks | Prevent stuck work and handle partial failure intentionally. |
| 4 | Async testing and capstone | Build and test a fake-transport URL checker with bounded concurrency. |

## Lessons

1. `01-concurrency-vs-parallelism-and-event-loops.md`
2. `02-coroutines-await-and-task-scheduling.md`
3. `03-timeouts-cancellation-and-cleanup.md`
4. `04-task-groups-and-result-handling.md`
5. `05-testing-async-code-with-fake-transports.md`
6. `06-async-url-checker-capstone.md`

## Capstone

Build an async URL checker for fictional service URLs. The capstone validates URL shape, uses a fake async transport instead of live networking, applies per-check timeouts, limits concurrency with a semaphore, summarizes results, and includes deterministic tests through an explicit `--test` mode.

## Quality Gates

- Learner can explain the difference between concurrency and parallelism.
- Learner can run and await coroutines without leaving tasks orphaned.
- Learner can use timeouts and cancellation cleanup without swallowing cancellation.
- Learner can choose between direct awaits, tasks, and `TaskGroup`.
- Learner can test async behavior with fake transports before touching real network clients.
- Learner can keep async examples bounded, privacy-safe, and deterministic.


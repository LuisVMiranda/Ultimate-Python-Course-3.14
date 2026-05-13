# Month 07: Queues, Backpressure, and Cancellation

## 🎯 Month Goal

This month teaches you how to coordinate background work with queues without hiding overload, losing tasks, or leaving workers stuck forever. You will learn how `queue.Queue` supports producer-consumer programs, how `maxsize` creates backpressure, how `task_done()` and `join()` prove work is complete, and how to design cancellation paths that shut down cleanly.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Work queues and producer-consumer thinking | Explain why queues create a safer handoff between producers and workers. |
| 2 | Backpressure, bounded queues, and task tracking | Use `maxsize`, timeouts, `task_done()`, and `join()` intentionally. |
| 3 | Cancellation, shutdown, priorities, and failed work | Stop workers cleanly and preserve failed tasks for review. |
| 4 | Work queue prototype capstone | Build and test a local work queue for fictional support tickets. |

## Lessons

1. `01-why-work-queues-exist.md`
2. `02-queue-maxsize-and-backpressure.md`
3. `03-producer-consumer-workers-and-task-done.md`
4. `04-cancellation-stop-signals-and-shutdown.md`
5. `05-priority-retry-and-dead-letter-queues.md`
6. `06-work-queue-prototype-capstone.md`

## Capstone

Build a local work queue prototype that processes fictional support tickets with bounded worker threads, backpressure, cooperative stop signals, failed-ticket reporting, and deterministic tests. The project avoids live systems, keeps all generated files under `generated/`, and models the reliability rules expected in real operations tooling.

## Quality Gates

- Learner can explain what a work queue does in plain language.
- Learner can choose a bounded queue size and explain the tradeoff.
- Learner can use `task_done()` and `join()` without deadlocking.
- Learner can stop worker threads with sentinels, events, or `Queue.shutdown()` knowledge.
- Learner can keep failed work visible instead of silently discarding it.
- Learner can test queue behavior without relying on fragile timing.

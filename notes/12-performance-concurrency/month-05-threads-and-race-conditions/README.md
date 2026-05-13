# Month 05: Threads and Race Conditions

## 🎯 Month Goal

By the end of this month, you will be able to explain what Python threads are good for, start and join worker threads, protect shared state with locks, collect threaded results with `ThreadPoolExecutor`, stop work cooperatively, and build a safe threaded downloader capstone that uses a fake local transport instead of live network calls.

This month is not about making every program faster. It is about learning how several waiting tasks can overlap, why shared mutable state becomes dangerous, and how professional code makes thread ownership, timeouts, cancellation, and result collection visible.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Thread mental model | Explain threads, blocking I/O, and the difference between waiting and CPU work. |
| 2 | Worker lifecycle | Start threads, pass arguments safely, and join workers before reading results. |
| 3 | Shared state | Recognize race conditions and protect critical sections with locks. |
| 4 | Thread pools and capstone | Use futures, timeouts, cooperative stop signals, and a fake downloader capstone. |

## Lessons

1. `01-when-threads-help-and-when-they-do-not.md`
2. `02-starting-joining-and-naming-worker-threads.md`
3. `03-race-conditions-locks-and-critical-sections.md`
4. `04-thread-pools-futures-and-result-collection.md`
5. `05-timeouts-cancellation-and-stop-signals.md`
6. `06-safe-threaded-downloader-capstone.md`

## Capstone

Build a safe threaded downloader for fictional documentation assets. The capstone validates URL shape, uses a fake transport instead of live networking, limits worker count, writes only inside a chosen output directory, protects a shared manifest with a lock, records failures without stopping the whole batch, and includes deterministic tests through an explicit `--test` mode.

## Quality Gates

- Learner can explain when threads help I/O-bound work and when they do not solve CPU-bound work.
- Learner can start, name, and join threads without reading incomplete results.
- Learner can identify shared mutable state and protect critical sections with locks.
- Learner can collect futures while preserving clear error handling.
- Learner can use cooperative stop signals instead of forcibly killing threads.
- Learner can keep downloader-style examples local, bounded, privacy-safe, and testable.


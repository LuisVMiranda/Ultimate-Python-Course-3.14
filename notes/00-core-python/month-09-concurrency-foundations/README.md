# Month 09: Concurrency Foundations

## 🎯 Month Goal

By the end of this month, learners should be able to explain when concurrency helps, choose between `asyncio`, threads, processes, and subinterpreters, and build a small concurrent tool without turning shared state into a hidden bug factory. The month builds toward a **concurrent website status checker** that validates URLs, uses bounded workers, applies timeouts, reports failures clearly, and keeps network-like behavior testable.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Concurrency mental models and tool choice | Explain concurrency, parallelism, I/O-bound work, CPU-bound work, and race conditions. |
| 2 | `asyncio` tasks, timeouts, and cancellation | Run cooperative tasks without blocking the event loop. |
| 3 | Threads, queues, locks, processes, and interpreters | Pick safe worker models for I/O-bound and CPU-bound jobs. |
| 4 | Testing, debugging, reliability, and capstone delivery | Build and test a bounded concurrent status checker. |

## 📚 Lessons

1. `01-concurrency-mental-models-and-safety.md`
2. `02-asyncio-coroutines-tasks-and-timeouts.md`
3. `03-threads-queues-and-shared-state.md`
4. `04-processes-interpreters-and-cpu-parallelism.md`
5. `05-testing-debugging-and-race-condition-prevention.md`
6. `06-concurrent-website-status-checker-capstone.md`

## 🧪 Capstone

Build a **concurrent website status checker** named `statuschecker` that can:

- Read URLs from a text file.
- Validate that each URL uses `http` or `https`.
- Reject empty lines, unsupported schemes, and credentials inside URLs.
- Check multiple URLs concurrently with a bounded worker count.
- Apply per-request timeouts.
- Report status code, elapsed time, and error category.
- Avoid printing secrets or entire response bodies.
- Keep URL validation, network checking, result formatting, and CLI parsing separate.
- Include tests that avoid live network dependency by using fake check functions or mocks.

## 🧼 Quality Gates

- The learner can explain concurrency versus parallelism in plain English.
- The learner can choose `asyncio`, threads, processes, or interpreters based on workload shape.
- The learner can explain why unbounded concurrency is risky.
- The learner can use `asyncio.timeout()` or explicit timeout parameters.
- The learner can protect shared state with locks or avoid shared state entirely.
- The learner can use `queue.Queue` for thread-safe work distribution.
- The learner can write process-pool code with top-level functions and a main guard.
- The learner can describe Python 3.14 concurrency changes: `InterpreterPoolExecutor`, `concurrent.interpreters`, process start-method changes, and free-threaded Python implications.
- The learner can test concurrent code through deterministic seams instead of relying only on timing.
- The learner can treat URLs, logs, and network output as security-sensitive.

## 🧭 Prerequisites And Review Links

Month 09 works best after the learner already understands functions, file handling, testing, exceptions, and module boundaries. The goal is not to make programs "multithreaded" just because concurrency sounds advanced. The goal is to help learners decide when overlapping work is useful, when it is dangerous, and how to keep concurrent code readable enough to debug under pressure.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Function boundaries | Concurrent programs become untestable when URL parsing, worker orchestration, logging, and formatting all live in one function. | Month 01 function design and Month 02 module structure. |
| Error handling and resilience | Timeouts, cancellation, retries, and worker failures need clear policies instead of silent exception swallowing. | Month 07 error boundaries, retries, and fallback rules. |
| Testing mindset | Timing-based bugs are easier to reason about when learners already know how to isolate behavior with seams and fakes. | Month 05 tests, debugging, and quality gates. |
| File and input validation | The capstone still starts with untrusted text input and should reject bad URLs before any check runs. | Month 02 file boundaries and Month 03 validation habits. |
| Performance reasoning | Concurrency is not free speed. Learners need a measurement-first mindset before picking worker models. | Earlier complexity habits plus the measurement mindset that leads into Month 11. |

> Concurrency is not a license to do more work recklessly. It is a way to organize waiting, isolation, and coordination so the same program becomes faster or more responsive without becoming less trustworthy.

## 🗺️ Lesson-To-Capstone Map

Each lesson should make one part of the final `statuschecker` utility easier to design, explain, and defend.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-concurrency-mental-models-and-safety.md` | Concurrency vocabulary and risk model | Helps learners justify bounded workers, timeouts, and shared-state restraint |
| `02-asyncio-coroutines-tasks-and-timeouts.md` | Cooperative concurrency mental model | Makes timeout and cancellation language clearer even if the capstone uses threads |
| `03-threads-queues-and-shared-state.md` | Safe threaded worker patterns | Supplies the main worker model for blocking URL checks and shared-result handling |
| `04-processes-interpreters-and-cpu-parallelism.md` | Isolation and CPU-bound tool selection | Prevents learners from reaching for the wrong model when work stops being network-bound |
| `05-testing-debugging-and-race-condition-prevention.md` | Deterministic review habits | Keeps the project testable through fake check functions, bounded inputs, and visible failure paths |
| `06-concurrent-website-status-checker-capstone.md` | Final concurrent CLI utility | Combines validation, worker orchestration, timeout policy, reporting, and tests |

## 🎓 Professional Study Expectations

Month 09 should feel like the point where learners stop treating "faster" as the only success metric. Professional concurrent code is judged by whether the behavior is understandable, bounded, observable, and safe under failure.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Tool choice | Learner can explain why `asyncio`, threads, processes, or interpreters match the workload shape. |
| Shared-state discipline | Learner reduces shared mutable state or protects it with explicit ownership rules. |
| Timeout and cancellation policy | Learner can explain what stops waiting, what gets retried, and what should fail fast. |
| Python 3.14 awareness | Learner can describe `InterpreterPoolExecutor`, `concurrent.interpreters`, free-threaded Python tradeoffs, and multiprocessing start-method changes accurately. |
| Testability | Learner proves behavior with fake check functions, deterministic seams, and targeted concurrency tests. |
| Security awareness | Learner treats URLs, logs, and response metadata carefully and does not drift into scanner-like behavior. |
| Operational judgment | Learner can describe bounds such as worker count, timeout values, and failure categories without hand-waving. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A `statuschecker` utility that can read a local URL list and validate each entry before running checks.
- A bounded concurrency design with explicit worker-count and timeout rules.
- A short written explanation of why the capstone uses threads for blocking network-style checks instead of processes or interpreters.
- Structured result reporting that separates success, HTTP errors, timeout failures, and validation failures.
- Tests that use fakes or mocks instead of depending on live public websites.
- A brief note on concurrency risks the learner intentionally avoided, such as unbounded fan-out, shared mutable state, or secret leakage in logs.
- A reflection on where free-threaded Python or interpreter pools might change design choices in a later, more advanced version of the tool.

## 🧠 Common Failure Patterns To Watch

Concurrent programs often look impressive before they are actually reliable. Learners should review for these issues before calling the capstone complete.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Spawning unbounded work | Timeouts, memory use, and accidental traffic bursts get harder to control | Keep worker counts explicit and proportional to the job |
| Choosing the wrong concurrency model | Complexity rises without real speed or responsiveness gains | Start from workload shape: waiting work, CPU work, isolation needs, and testability |
| Sharing mutable state casually | Race conditions appear only under unlucky timing | Prefer queues, immutable inputs, return values, or one clear owner |
| Treating timeouts as optional | A hung worker can stall the whole run | Put timeout policy in the design, not as an afterthought |
| Depending on live websites for tests | Tests become flaky, slow, or ethically noisy | Use fake check functions, deterministic fixtures, and local failure simulation |
| Logging full URLs, tokens, or raw payloads | Private information leaks into console output and logs | Report safe summaries, categories, and bounded metadata |
| Assuming free-threaded Python removes all concurrency design risk | Races, iterator hazards, and extension compatibility issues still exist | Keep ownership rules, synchronization, and compatibility checks explicit |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 09 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The tool runs, but concurrency choices are not justified, timeouts are weak, or tests depend too much on real timing or public services. |
| Meets expectations | The tool validates input, uses bounded workers, reports failures clearly, and proves important behavior with deterministic tests. |
| Strong | The learner can defend tool choice, shared-state rules, timeout policy, and logging safety while keeping the design small and readable. |
| Professional | The learner explains workload tradeoffs, Python 3.14 concurrency options, failure visibility, and operational limits with calm engineering judgment. |

## 👩‍🏫 Instructor Notes

- Push learners to justify the concurrency model in words before they write worker code. Many weak projects skip the decision and copy a pattern blindly.
- Keep the capstone defensive and local-first. This is a status checker for controlled practice input, not a scanner or load-testing tool.
- Ask where the real boundaries live: URL validation, worker submission, timeout handling, result aggregation, and output formatting.
- Review Python 3.14 claims carefully. Learners should know that `InterpreterPoolExecutor` and `concurrent.interpreters` exist, but they should also understand the isolation, compatibility, and pickling constraints before treating them as a default answer.

## 🔗 Core References

- [Python 3.14 `asyncio` documentation](https://docs.python.org/3.14/library/asyncio.html)
- [Python 3.14 Coroutines and Tasks](https://docs.python.org/3.14/library/asyncio-task.html)
- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Python 3.14 `concurrent.futures` documentation](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python 3.14 `concurrent.interpreters` documentation](https://docs.python.org/3.14/library/concurrent.interpreters.html)
- [Python 3.14 `multiprocessing` documentation](https://docs.python.org/3.14/library/multiprocessing.html)
- [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html)
- [What’s New in Python 3.14](https://docs.python.org/3.14/whatsnew/3.14.html)
- [Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)

# Month 08: Subinterpreters and Isolated Workers

## 🎯 Month Goal

This month teaches you how Python 3.14 subinterpreters fit between threads and processes. You will learn what interpreter isolation means, why `InterpreterPoolExecutor` can run CPU work in parallel, how data crosses interpreter boundaries, and how to build a small isolated-worker experiment that remains local, deterministic, and safe to test.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Interpreter isolation and mental models | Explain how subinterpreters differ from threads, processes, and async tasks. |
| 2 | Data boundaries and communication | Choose simple copyable data and avoid unsafe dynamic code or shared mutable state. |
| 3 | Executor-based isolated workers | Use `InterpreterPoolExecutor` carefully, with fallbacks and measurable expectations. |
| 4 | Isolated worker experiment capstone | Build and test a local worker experiment with structured results and a report. |

## Lessons

1. `01-what-subinterpreters-are.md`
2. `02-isolation-state-and-imports.md`
3. `03-communication-copying-and-pickle-boundaries.md`
4. `04-interpreter-pool-executor-basics.md`
5. `05-choosing-between-threads-processes-and-interpreters.md`
6. `06-isolated-worker-experiment-capstone.md`

## Capstone

Build a local isolated-worker experiment that analyzes fictional support-message batches. The project uses `InterpreterPoolExecutor` when available, falls back to a thread executor for environments that cannot run Python 3.14 yet, writes one privacy-aware JSON report under `generated/`, and includes deterministic tests.

## Quality Gates

- Learner can explain that an interpreter is an isolated Python runtime state inside one process.
- Learner can distinguish subinterpreters from async tasks, threads, and processes.
- Learner can avoid sharing mutable Python objects across interpreter boundaries.
- Learner can explain why pickle-like serialization affects inputs, outputs, errors, and security.
- Learner can use `InterpreterPoolExecutor` only for importable, top-level, copyable worker functions.
- Learner can build fallback-safe tests without relying on machine-specific parallel speedups.

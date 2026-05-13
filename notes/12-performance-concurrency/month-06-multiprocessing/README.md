# Month 06: Multiprocessing

## 🎯 Month Goal

This month teaches you how to use separate Python processes for CPU-bound work without turning every program into a harder-to-debug system. You will learn why processes can use multiple CPU cores, why they need importable functions and picklable data, and how to design worker pools that return clear results instead of sharing messy state.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Processes, threads, and CPU-bound work | Explain when process-based parallelism is worth the overhead. |
| 2 | Start methods, importable `__main__`, and pickling | Write process-safe scripts that work on Windows and modern POSIX Python. |
| 3 | `ProcessPoolExecutor` basics | Submit CPU jobs, collect results, handle failures, and shut down cleanly. |
| 4 | Worker counts, chunks, and result design | Build a bounded CPU worker pool capstone with deterministic checks. |

## Lessons

1. `01-processes-vs-threads-for-cpu-work.md`
2. `02-start-methods-importable-main-and-pickling.md`
3. `03-process-pool-executor-basics.md`
4. `04-worker-counts-chunks-and-overhead.md`
5. `05-sharing-less-and-reporting-results.md`
6. `06-cpu-worker-pool-capstone.md`

## Capstone

Build a local CPU worker pool that scores fictional security-audit events, writes a privacy-safe JSON report, and includes deterministic tests. The capstone keeps all data local, avoids live systems, and models the process boundaries that real production batch jobs need.

## Quality Gates

- Learner can explain why CPU-bound pure Python work often needs processes rather than threads.
- Learner can protect multiprocessing code with `if __name__ == "__main__":`.
- Learner can design picklable worker inputs and return values.
- Learner can choose conservative worker counts and chunk sizes.
- Learner can avoid shared mutable state unless there is a clear reason.
- Learner can run deterministic checks for process-pool code.


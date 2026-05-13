# Month 09: Free-Threaded Python Concepts

## 🎯 Month Goal

This month teaches you how to reason about Python's free-threaded build without turning it into a magic performance promise. You will learn what changes when the global interpreter lock can be disabled, how to detect runtime capability, how to audit shared-state assumptions, how extension compatibility affects real projects, and how to build a local compatibility review report.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Free-threaded mental models | Explain what the GIL usually protects and what free-threaded Python changes. |
| 2 | Runtime detection and compatibility | Inspect whether the current interpreter build supports free threading. |
| 3 | Shared state and dependency review | Find thread-safety risks before trying to scale threaded work. |
| 4 | Compatibility review capstone | Build and test a local report that flags free-threaded readiness risks. |

## Lessons

1. `01-what-free-threaded-python-changes.md`
2. `02-detecting-gil-and-runtime-capabilities.md`
3. `03-shared-state-audit-and-lock-discipline.md`
4. `04-extension-and-dependency-compatibility.md`
5. `05-measuring-threaded-cpu-work-honestly.md`
6. `06-free-threaded-compatibility-review-capstone.md`

## Capstone

Build a local compatibility review tool for fictional Python project metadata. The tool checks runtime information, scans declared concurrency practices, flags dependency compatibility risks, writes one privacy-safe JSON report under `generated/`, and includes deterministic tests.

## Quality Gates

- Learner can explain that free-threaded Python allows threads to run Python bytecode in parallel when the GIL is disabled.
- Learner can distinguish a free-threaded build from a normal build and from ordinary threaded code.
- Learner can use `sysconfig.get_config_var("Py_GIL_DISABLED")`, `sys._is_gil_enabled()`, and `sys.flags.gil` defensively.
- Learner can identify shared mutable state, iterator sharing, warning filters, context inheritance, and C-extension compatibility as review areas.
- Learner can protect shared state with explicit synchronization instead of relying on implementation details.
- Learner can write compatibility reports without using real private code, live systems, or unsupported performance claims.

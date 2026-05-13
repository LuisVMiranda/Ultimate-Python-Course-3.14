# What Subinterpreters Are

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain subinterpreters in everyday language.
- Describe how subinterpreters relate to threads, processes, and async tasks.
- Identify why Python 3.14 made `InterpreterPoolExecutor` important for CPU work.
- Write a small availability check that keeps examples friendly across machines.

## 🧠 Layman Explanation

Imagine one office building with several locked rooms. Each room has its own desk, notebooks, tools, and worker. The rooms are inside the same building, but a notebook left in one room is not automatically visible in another room.

A Python subinterpreter is one of those rooms. It is a separate Python runtime state inside the same operating-system process. It can run Python code with its own imports and module state, but it does not casually share mutable Python objects with other interpreters.

> Key mental model: a subinterpreter is not a faster thread; it is an isolated Python room inside the same process.

## 🌍 Why This Matters

Python 3.14 introduces `InterpreterPoolExecutor`, a high-level way to run work in multiple interpreters. This matters because each worker interpreter has its own Global Interpreter Lock, often called the GIL. For CPU-heavy pure Python work, that can enable true multi-core parallelism without launching separate operating-system processes.

This does not make subinterpreters the default answer. They are newer, stricter, and more isolated. They are useful when your worker function has simple inputs, simple outputs, importable code, and a clear reason to avoid normal threads or process pools.

| Tool | Best Mental Model | Good Fit | Main Caution |
|---|---|---|---|
| Async tasks | One worker juggling waits | Many network or file waits | Not CPU parallelism. |
| Threads | Several workers sharing one room | Blocking I/O and simple background tasks | Shared mutable state can race. |
| Processes | Separate buildings | Heavy CPU work and strong isolation | More startup and memory overhead. |
| Subinterpreters | Locked rooms in one building | CPU work with explicit data copying | Newer API and stricter sharing boundaries. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Interpreter | A Python execution environment with runtime state. | Holds imports, globals, and module objects. |
| Subinterpreter | Another interpreter inside the same process. | Runs isolated Python work without a new process. |
| Isolation | Most mutable objects are not shared directly. | Reduces accidental shared-state bugs. |
| Multi-core parallelism | Work can run on different CPU cores. | Helps CPU-bound tasks when overhead is worth it. |

## 💻 Code Example

This small check is intentionally conservative. It lets a teaching script explain whether the learner's current Python can use `InterpreterPoolExecutor`.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InterpreterFeatureReport:
    python_supports_interpreter_pool: bool
    message: str


def check_interpreter_pool_support() -> InterpreterFeatureReport:
    try:
        from concurrent.futures import InterpreterPoolExecutor  # noqa: F401
    except ImportError:
        return InterpreterFeatureReport(
            python_supports_interpreter_pool=False,
            message="This Python cannot import InterpreterPoolExecutor.",
        )

    return InterpreterFeatureReport(
        python_supports_interpreter_pool=True,
        message="This Python can import InterpreterPoolExecutor.",
    )


def main() -> None:
    report = check_interpreter_pool_support()
    print(report.message)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating subinterpreters as a drop-in replacement for every thread.
- Expecting mutable objects to stay synchronized across interpreters.
- Measuring one tiny task and assuming subinterpreters are always faster.
- Forgetting that the feature depends on Python 3.14 or newer.
- Teaching dynamic code execution before learners understand isolation and trust boundaries.

## 💡 Reminder

Use subinterpreters when isolation and parallel CPU execution solve a real problem, not because the API is new.

## 🧼 Clean-Code Lens

- Keep worker functions small and top-level.
- Pass simple data such as strings, numbers, tuples, and dictionaries of plain values.
- Return simple structured summaries instead of mutating shared state.
- Add a fallback path for learners who cannot run Python 3.14 locally yet.
- Measure real workloads before claiming a speedup.

## 🧪 Practice Tasks

1. Run the support-check script on your machine and record the output.
2. Write one sentence explaining why subinterpreters are more isolated than normal threads.
3. List two workloads where subinterpreters might be worth testing.
4. List two workloads where async tasks or threads would still be simpler.
5. Add a `python_version` field to the report without changing the support decision.

## ✅ Knowledge Check

1. What everyday analogy did this lesson use for subinterpreters?
2. Why can multiple interpreters help CPU-bound work more than ordinary threads?
3. What is one reason subinterpreters are not always the best tool?
4. Why should beginner examples include an availability check?
5. What kind of data should you prefer at interpreter boundaries?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: locked rooms, separate GIL, overhead, Python version, simple copyable data
  WATCH: do not claim universal speedups
END

PRACTICE
BEGIN
  CHECK: local Python version and availability result
  COMPARE: async wait work, thread I/O work, process CPU work, interpreter CPU work
  EXTEND: version metadata only
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `InterpreterPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#interpreterpoolexecutor)
- [Official Python 3.14 documentation: `concurrent.interpreters`](https://docs.python.org/3.14/library/concurrent.interpreters.html)
- [Official Python 3.14 documentation: `concurrent.futures`](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python glossary: global interpreter lock](https://docs.python.org/3.14/glossary.html#term-global-interpreter-lock)

## 🧭 Takeaways

- Subinterpreters are isolated Python runtime states inside one process.
- `InterpreterPoolExecutor` gives beginners a familiar executor interface for interpreter workers.
- Isolation reduces shared-state confusion, but it also requires careful data boundaries.
- New concurrency tools still need measurement, tests, and conservative claims.

# What Free-Threaded Python Changes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain free-threaded Python in everyday language.
- Describe what the global interpreter lock normally limits.
- Identify why existing threaded code may need review before running without the GIL.
- Avoid making performance claims before measuring the real workload.

## 🧠 Layman Explanation

Imagine a small workshop with many workers but one shared toolbox. In normal CPython, the global interpreter lock is like a rule that lets only one worker use the main toolbox at a time when running Python bytecode. The workers can still wait on files, networks, or databases together, but only one is actively using the central Python machinery at a time.

Free-threaded Python changes that rule for special builds of CPython. Multiple threads may run Python bytecode at the same time. That can help CPU-heavy threaded programs, but it also exposes sloppy shared-state habits that the old rule accidentally hid.

> Key mental model: free-threaded Python removes a broad safety blanket, so your code must bring its own smaller, deliberate locks.

## 🌍 Why This Matters

Backend systems, data processors, desktop tools, and automation workers often use threads because threads share memory and are convenient for coordinating work. With the regular GIL-enabled build, CPU-heavy Python threads usually do not scale across cores. With a free-threaded build, threads can use multiple cores, but shared mutable objects become more important to audit.

| Idea | Meaning | Practical Use |
|---|---|---|
| GIL | A CPython lock that normally lets only one thread run Python bytecode at a time. | Explains why CPU-heavy threads often do not speed up normal CPython code. |
| Free-threaded build | A CPython build that can run with the GIL disabled. | Allows real threaded parallelism for code designed safely for it. |
| Shared mutable state | Data that more than one thread can change. | Needs locks, queues, or ownership boundaries. |
| Compatibility review | A structured check before adopting a runtime mode. | Finds thread-safety and dependency risks early. |

## 📚 Concept Walkthrough

Free-threaded Python is not a new concurrency API. You still use familiar tools such as `threading.Thread`, `threading.Lock`, `queue.Queue`, and `concurrent.futures.ThreadPoolExecutor`. The difference is the runtime model underneath those tools.

| Regular GIL-Enabled CPython | Free-Threaded CPython |
|---|---|
| One thread executes Python bytecode at a time. | Multiple threads can execute Python bytecode at the same time. |
| Some accidental safety comes from serialized bytecode execution. | Code must not depend on accidental serialization. |
| CPU-heavy Python threads often disappoint. | CPU-heavy threaded code may benefit if designed well. |
| Extension compatibility is usually ordinary dependency compatibility. | C extensions may need explicit free-threaded support or may re-enable the GIL. |

The professional question is not "Can I turn this on?" The professional question is "What assumptions does this code make about shared memory, dependencies, and measurement?"

## 💻 Code Example

This small example models a compatibility checklist item. It does not require a free-threaded build. It teaches the review habit: classify shared values before trying to make code faster.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SharedValue:
    name: str
    mutable: bool
    touched_by_threads: bool
    protected_by_lock: bool


def classify_shared_value(value: SharedValue) -> str:
    if not value.touched_by_threads:
        return "low: not shared across threads"
    if not value.mutable:
        return "low: immutable shared value"
    if value.protected_by_lock:
        return "medium: mutable but explicitly protected"
    return "high: mutable shared value without a lock"


def review_values(values: list[SharedValue]) -> dict[str, str]:
    return {value.name: classify_shared_value(value) for value in values}


def main() -> None:
    values = [
        SharedValue("settings", mutable=False, touched_by_threads=True, protected_by_lock=False),
        SharedValue("processed_count", mutable=True, touched_by_threads=True, protected_by_lock=True),
        SharedValue("seen_ids", mutable=True, touched_by_threads=True, protected_by_lock=False),
    ]
    for name, risk in review_values(values).items():
        print(f"{name}: {risk}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating free-threaded Python as a switch that makes every program faster.
- Assuming existing threaded code is safe because it seemed stable under the normal GIL.
- Sharing lists, dictionaries, counters, or iterators between threads without an ownership rule.
- Ignoring C-extension and package compatibility.
- Benchmarking one tiny demo and turning it into a broad rule.

## 💡 Reminder

Free-threaded Python is a runtime capability. Correct threaded design is still your responsibility.

## 🧼 Clean-Code Lens

- Prefer immutable messages between threads when possible.
- Put every mutable shared object on a review list.
- Use `threading.Lock`, queues, or parent-owned aggregation instead of casual shared mutation.
- Keep CPU benchmarks separate from correctness tests.
- Document whether a lesson, script, or project was tested on a free-threaded build.

## 🧪 Practice Tasks

1. Add a fourth `SharedValue` named `cache` that is mutable, shared, and protected.
2. Change the risk labels to include a numeric severity from 1 to 3.
3. Add a function that returns only the high-risk values.
4. Write a short paragraph explaining why immutable shared values are easier to reason about.
5. List two project files you would inspect first before enabling a free-threaded runtime.

## ✅ Knowledge Check

1. What does the GIL normally limit in CPython?
2. Why can free-threaded Python reveal bugs in shared-state code?
3. Why is a lock still useful when built-in containers have some internal protections?
4. What kind of workload is most likely to benefit from true threaded parallelism?
5. Why should compatibility review come before performance claims?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: bytecode, shared mutable state, explicit lock, CPU-bound threaded work, review before benchmark
  WATCH: do not claim every threaded program gets faster
END

PRACTICE
BEGIN
  EXTEND: cache item, severity mapping, high-risk filter
  EXPLAIN: immutability reduces coordination
  INSPECT: thread workers, globals, dependency list, extension packages
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Python support for free threading](https://docs.python.org/3.14/howto/free-threading-python.html)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)
- [Official Python 3.14 glossary: free threading and global interpreter lock](https://docs.python.org/3.14/glossary.html)
- [PEP 703: Making the Global Interpreter Lock Optional in CPython](https://peps.python.org/pep-0703/)

## 🧭 Takeaways

- Free-threaded Python changes how much threaded Python code can run in parallel.
- The main engineering risk is not syntax; it is hidden shared-state assumptions.
- Explicit synchronization is clearer than relying on CPython implementation details.
- Performance claims need workload-specific measurement.

# Choosing The Right Execution Model

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Match sequential code, async tasks, threads, processes, interpreters, and queues to appropriate work.
- Explain why "more concurrency" is not automatically faster.
- Choose a simple execution model before reaching for a complex one.
- Document why a capstone uses or avoids a concurrency technique.

## 🧠 Layman Explanation

Execution models are like transportation choices. Walking, biking, driving, and flying all move people, but the best choice depends on distance, cargo, cost, traffic, and risk. Using a plane to cross the street is not advanced. It is the wrong tool.

> Key mental model: choose concurrency for the bottleneck you measured or can clearly explain, not for the resume keyword.

## 🌍 Why This Matters

Professional Python work often mixes different kinds of waiting and work. A backend service waits on I/O, a data tool may use CPU-heavy transformations, and a desktop app must stay responsive. The capstone should show that you know the difference.

| Execution Model | Best Fit | Main Risk |
|---|---|---|
| Sequential code | Small, simple, deterministic work | May hide slow repeated work. |
| `asyncio` | Many waiting operations in one thread | Blocking calls freeze the loop. |
| Threads | Blocking I/O or worker coordination | Shared state races. |
| Processes | CPU-heavy work with isolation | Serialization and startup overhead. |
| Subinterpreters | Isolated in-process workers | Package compatibility and shareability limits. |
| Queues | Backpressure and worker handoff | Deadlocks if task tracking is wrong. |
| Caches | Repeated pure results | Stale data and unsafe keys. |

## 📚 Concept Walkthrough

For the Month 12 toolkit, keep the execution model conservative:

- Use sequential validation because it is clear and cheap.
- Use `asyncio` for fake enrichment because it models waiting on I/O without live network calls.
- Use a bounded thread queue for independent report formatting because it teaches backpressure.
- Use caching only for pure summary calculations.
- Avoid multiprocessing and subinterpreters in the main capstone unless you add a separate extension task, because the core project already has enough moving parts.

This is not a step backward. It is professional restraint.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadSignal:
    name: str
    waits_on_io: bool
    uses_shared_state: bool
    cpu_heavy: bool
    repeats_same_inputs: bool


def recommend_model(signal: WorkloadSignal) -> str:
    if signal.cpu_heavy and not signal.uses_shared_state:
        return "consider process or interpreter workers after measuring serialization cost"
    if signal.waits_on_io and not signal.uses_shared_state:
        return "consider asyncio with timeouts and structured cancellation"
    if signal.waits_on_io and signal.uses_shared_state:
        return "consider bounded thread workers with locks or queues"
    if signal.repeats_same_inputs:
        return "consider a small cache with explicit invalidation"
    return "start sequential and measure before changing"


def demo() -> None:
    signals = (
        WorkloadSignal("fixture validation", False, False, False, False),
        WorkloadSignal("fake status enrichment", True, False, False, False),
        WorkloadSignal("summary by team", False, False, False, True),
    )
    for signal in signals:
        print(f"{signal.name}: {recommend_model(signal)}")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Using async functions while still doing blocking work inside them.
- Sharing mutable dictionaries between threads without a lock or queue.
- Sending huge objects to processes and ignoring serialization cost.
- Treating subinterpreters as a security sandbox.
- Caching results that depend on hidden time, user, tenant, or permission state.

## 💡 Reminder

The simplest model that is correct, measurable, and explainable is usually the strongest portfolio choice.

## 🧼 Clean-Code Lens

- Keep model-selection reasoning close to the workload.
- Prefer queues over shared mutable lists for worker handoff.
- Keep cache input keys explicit and privacy-safe.
- Add timeouts to waiting operations.
- State why excluded models were excluded.

## 🧪 Practice Tasks

1. Add a workload signal for CPU-heavy image resizing.
2. Explain why a small validation function should stay sequential.
3. Describe when a thread queue is clearer than shared state.
4. Write a warning note for unsafe cache keys.
5. Decide whether the final capstone needs multiprocessing and justify the answer.

## ✅ Knowledge Check

1. Why is async a poor fit for CPU-heavy loops by itself?
2. What does a bounded queue add to worker coordination?
3. Why can process workers be expensive for large inputs?
4. Why are subinterpreters not a security boundary?
5. What must be true before a cache is safe?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: event loop blocking, backpressure, serialization, same-process limits, explicit pure keys
  WATCH: choose based on workload, not novelty
END

PRACTICE
BEGIN
  COMPARE: CPU, I/O, shared state, repeated inputs
  JUSTIFY: keep capstone focused unless measured need appears
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `asyncio` tasks](https://docs.python.org/3.14/library/asyncio-task.html)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)
- [Official Python 3.14 documentation: `multiprocessing`](https://docs.python.org/3.14/library/multiprocessing.html)
- [Official Python 3.14 documentation: `concurrent.futures`](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Official Python 3.14 documentation: `concurrent.interpreters`](https://docs.python.org/3.14/library/concurrent.interpreters.html)

## 🧭 Takeaways

- Execution models solve different problems.
- Sequential code is valid when it is clear and fast enough.
- Async is for waiting, not magic speed.
- Queues make handoff and backpressure explicit.
- Excluding a tool for a good reason is engineering judgment.

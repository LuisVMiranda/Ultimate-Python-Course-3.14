# Choosing Between Threads, Processes, and Interpreters

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Compare threads, processes, and subinterpreters without hype.
- Match concurrency tools to workload shape and operational constraints.
- Explain why measurement matters before optimization decisions.
- Write a small decision helper that documents tradeoffs.

## 🧠 Layman Explanation

Choosing a concurrency tool is like choosing a vehicle. A bicycle, van, and train can all move things, but they solve different problems. Picking the biggest option for every errand wastes time and money. Picking the smallest option for heavy freight can fail completely.

Threads, processes, and subinterpreters all move work away from the main flow, but they have different costs and safety rules.

> Key mental model: choose the smallest tool that handles the workload honestly.

## 🌍 Why This Matters

Job-market code is full of performance claims that were never measured. A professional developer needs a decision process: identify the bottleneck, classify the work, estimate overhead, test on realistic data, and keep the design easy to operate.

Subinterpreters are exciting because they can offer CPU parallelism with less process overhead in some cases. That does not erase the value of threads for I/O, processes for mature isolation, or async tasks for many waiting operations.

| Question | If Yes | Likely Tool To Try First |
|---|---|---|
| Is the work mostly waiting on network or file I/O? | Many waits, little CPU. | Async tasks or threads. |
| Does the code need mature OS-level isolation? | Separate memory and failure boundaries. | Processes. |
| Is the CPU work pure Python with simple messages? | Copyable inputs and outputs. | Subinterpreters or processes. |
| Does the work mutate shared state often? | Shared lists, caches, counters. | Redesign boundaries before choosing. |
| Is the task tiny? | Startup cost dominates. | Keep it simple and sequential. |

## 📚 Concept Walkthrough

| Factor | Why It Matters | Professional Question |
|---|---|---|
| Startup overhead | Worker setup costs time. | How large is each unit of work? |
| Data transfer | Copying can cost more than computing. | Can the message be smaller? |
| Isolation | Stronger boundaries reduce some bugs. | What failure boundary do we need? |
| Debuggability | More workers can mean harder errors. | Can tests reproduce failures deterministically? |

## 💻 Code Example

This decision helper is not magic. It documents reasoning so a team can challenge and improve it.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WorkloadProfile:
    mostly_waiting: bool
    cpu_heavy: bool
    needs_strong_process_isolation: bool
    simple_copyable_messages: bool
    task_count: int


def recommend_tool(profile: WorkloadProfile) -> str:
    if profile.task_count <= 1:
        return "sequential: one task is usually not worth worker overhead"
    if profile.needs_strong_process_isolation:
        return "processes: use OS-level isolation and mature process tooling"
    if profile.mostly_waiting and not profile.cpu_heavy:
        return "async or threads: overlap waiting work before adding CPU workers"
    if profile.cpu_heavy and profile.simple_copyable_messages:
        return "subinterpreters or processes: measure both with realistic batches"
    if profile.cpu_heavy:
        return "redesign messages first: large shared state will hide parallel benefits"
    return "sequential first: measure before adding concurrency"


def main() -> None:
    profile = WorkloadProfile(
        mostly_waiting=False,
        cpu_heavy=True,
        needs_strong_process_isolation=False,
        simple_copyable_messages=True,
        task_count=100,
    )
    print(recommend_tool(profile))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Choosing subinterpreters because they are new instead of because the workload fits.
- Replacing a readable sequential script before profiling it.
- Ignoring data-transfer cost between workers.
- Treating process isolation and interpreter isolation as identical.
- Forgetting operational concerns such as logging, deployment Python version, and test reliability.

## 💡 Reminder

A good concurrency decision includes the rejected options and the reason they were rejected.

## 🧼 Clean-Code Lens

- Write down workload assumptions before changing architecture.
- Keep the sequential version as a correctness reference when practical.
- Benchmark realistic task sizes, not only tiny examples.
- Prefer explicit messages and structured results.
- Review security and privacy boundaries before introducing worker pools.

## 🧪 Practice Tasks

1. Create a workload profile for a CSV report generator.
2. Create a workload profile for a fake URL health checker.
3. Create a workload profile for a CPU-heavy text analysis job.
4. Add a `large_messages` field and update the recommendation.
5. Write a short note explaining what you would measure before choosing subinterpreters.

## ✅ Knowledge Check

1. Why is "new API" not a good enough reason to choose subinterpreters?
2. Which tool is usually a better first try for many waiting operations?
3. Why might processes still be preferred over subinterpreters?
4. What can make worker data transfer more expensive than the work itself?
5. Why should the sequential version sometimes remain as a correctness reference?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: workload fit, async or threads, OS isolation, copy overhead, correctness baseline
  WATCH: benchmark realistic data
END

PRACTICE
BEGIN
  CLASSIFY: waiting vs CPU, isolation need, message size, task count
  MEASURE: runtime, memory, failure behavior, readability
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `concurrent.futures`](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Official Python 3.14 documentation: `InterpreterPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#interpreterpoolexecutor)
- [Official Python 3.14 documentation: `ProcessPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#processpoolexecutor)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)

## 🧭 Takeaways

- Threads, processes, and subinterpreters are tradeoffs, not rankings.
- Subinterpreters are most promising when CPU work and message boundaries fit.
- Measurement protects you from both premature optimization and outdated assumptions.
- Professional concurrency decisions should be documented and testable.

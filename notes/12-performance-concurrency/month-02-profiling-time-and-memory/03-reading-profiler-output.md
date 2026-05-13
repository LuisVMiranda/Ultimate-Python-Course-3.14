# 03 - Reading Profiler Output

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Interpret common `cProfile` columns.
- Explain call counts, total time, and cumulative time.
- Identify a likely optimization target.
- Avoid blaming a function without understanding its role.

## 🧠 Layman Explanation

Profiler output can look like a receipt with too many numbers. Each row says, "This function was called this many times and used this much measured time."

Your job is not to panic at every number. Your job is to notice patterns: a function called too often, a function doing too much internally, or a wrapper that only looks expensive because it calls other work.

> Mental model: profiler rows are clues, not verdicts.

## 🌍 Why This Matters

In real code reviews, performance discussions often fail because people point at different numbers. One person says, "This function is slow." Another asks, "Slow by itself, or slow because it calls the whole report?"

Learning the profiler columns gives you shared vocabulary for that conversation.

## 📚 Concept Walkthrough

| Column | Plain Meaning | How To Use It |
|---|---|---|
| `ncalls` | How often the function ran | Repeated tiny work may add up |
| `tottime` | Time inside that function only | Useful for finding expensive local logic |
| `cumtime` | Time inside the function and its callees | Useful for finding broad workflows |
| `percall` | Time divided by calls | Useful for spotting costly repeated calls |

## 💻 Code Example

This example prints a short interpretation beside a profile report.

```python
from __future__ import annotations

import cProfile
import io
import pstats
from pstats import SortKey


def clean_label(label: str) -> str:
    return label.strip().lower().replace(" ", "-")


def build_labels(count: int) -> list[str]:
    if count <= 0:
        raise ValueError("count must be positive")
    raw = (" New ", "Waiting Customer", "Resolved", "Triaged")
    return [clean_label(raw[index % len(raw)]) for index in range(count)]


def count_labels(labels: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for label in labels:
        counts[label] = counts.get(label, 0) + 1
    return counts


def workload() -> dict[str, int]:
    labels = build_labels(4_000)
    return count_labels(labels)


def profile_workload() -> str:
    profiler = cProfile.Profile()
    profiler.enable()
    result = workload()
    profiler.disable()

    stream = io.StringIO()
    pstats.Stats(profiler, stream=stream).strip_dirs().sort_stats(SortKey.TIME).print_stats(8)
    interpretation = [
        f"Result keys: {sorted(result)}",
        "Reading tip: SortKey.TIME emphasizes time spent inside each function.",
        "Reading tip: SortKey.CUMULATIVE emphasizes functions plus the work they call.",
    ]
    return "\n".join(interpretation) + "\n\n" + stream.getvalue()


def main() -> None:
    print(profile_workload())


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Confusing `tottime` and `cumtime` | May blame a coordinator function | Check what the function calls |
| Ignoring `ncalls` | Repeated small costs disappear mentally | Watch high call counts |
| Optimizing built-ins first | Built-ins are often already efficient | Look for your own avoidable work |
| Reading profiler rows without workload context | Numbers lose meaning | Keep workload notes beside output |

## 💡 Reminder

Ask whether a row is expensive because it works hard, because it runs often, or because it calls other work.

## 🧼 Clean-Code Lens

- Prefer readable helper names so profiler output is understandable.
- Keep coordination functions separate from calculation functions.
- Record the sort key used in the report.
- Treat profiler output as a discussion starter.
- Make one change at a time after identifying a likely target.

## 🧪 Practice Tasks

1. Sort by `SortKey.CUMULATIVE` and compare which rows move upward.
2. Increase the workload to `8_000` labels and inspect call counts.
3. Add a new helper function and see whether its name appears.
4. Write a short review comment naming the likely hot path and the evidence.

## ✅ Knowledge Check

1. What does `ncalls` tell you?
2. What is the difference between `tottime` and `cumtime`?
3. Why can a coordinator function have high cumulative time?
4. Why should workload context stay with profiler output?
5. What should you do before making several optimization changes?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: cumulative sort, larger workload, helper name, evidence wording
  WATCH: do not blame a wrapper without checking callees
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: call count, internal vs including callees, orchestration, context, one change
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: The Python Profilers](https://docs.python.org/3.14/library/profile.html)
- [Python 3.14 Standard Library: `pstats.Stats.sort_stats`](https://docs.python.org/3.14/library/profile.html#pstats.Stats.sort_stats)
- [Python 3.14 Standard Library: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)

## 🧭 Takeaways

- Profiler output needs interpretation.
- `tottime` and `cumtime` answer different questions.
- High call counts can turn tiny work into meaningful cost.
- Workload notes make profiler rows useful.
- Change code after evidence, not before.


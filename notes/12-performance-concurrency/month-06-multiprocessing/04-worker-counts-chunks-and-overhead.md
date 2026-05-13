# Worker Counts, Chunks, and Overhead

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose conservative process worker counts.
- Explain why too many workers can make a program slower.
- Use `chunksize` with process-pool `map()` for many small jobs.
- Separate measurement evidence from guesses.

## 🧠 Layman Explanation

If one person can carry one box, hiring four people may help move a room faster. Hiring four hundred people for a tiny closet creates crowding, confusion, and more coordination than movement. Process pools have the same problem: more workers can help only when the work is large enough and independent enough.

> Key mental model: the best worker count is a measured tradeoff, not a badge of seriousness.

Processes consume memory, need startup time, serialize input, and serialize output. `chunksize` can reduce coordination overhead when you have many small items, because each worker receives a bundle instead of one tiny job at a time.

## 🌍 Why This Matters

In real jobs, multiprocessing often runs on shared laptops, CI agents, containers, and servers with other workloads. Aggressive worker counts can starve other processes, increase memory use, and make timing results noisy. Professional scripts default to conservative limits and let operators override them intentionally.

| Decision | Conservative Default | Why |
|---|---|---|
| Worker count | `min(4, os.process_cpu_count() or 1)` for lessons | Avoids overwhelming small machines. |
| Tiny jobs | Batch or use `chunksize` | Reduces task-dispatch overhead. |
| Huge inputs | Send paths or compact records | Avoids repeated serialization of large objects. |
| Benchmarking | Run multiple scenarios locally | One run is not proof. |
| CI behavior | Keep workloads bounded | Prevents slow or flaky checks. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Worker count | Number of process workers in the pool. | Controls parallelism and resource use. |
| Chunk | Group of input items sent together. | Reduces overhead for many small jobs. |
| Startup overhead | Time to create workers. | Makes tiny workloads poor candidates. |
| Serialization overhead | Time to copy data across processes. | Encourages compact job records. |
| Measurement noise | Variation between runs. | Requires careful conclusions. |

## 💻 Code Example

This example compares a few small chunk sizes for fictional CPU checks. It prints timing data, but it does not claim one universal winner.

```python
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from hashlib import blake2b
from os import process_cpu_count
from time import perf_counter


def checksum_score(record_id: str) -> int:
    payload = record_id.encode("utf-8")
    for _ in range(1_000):
        payload = blake2b(payload, digest_size=16).digest()
    return sum(payload)


def run_with_chunks(record_ids: list[str], chunksize: int) -> tuple[int, float]:
    workers = min(4, process_cpu_count() or 1)
    started = perf_counter()
    with ProcessPoolExecutor(max_workers=workers) as executor:
        scores = list(executor.map(checksum_score, record_ids, chunksize=chunksize))
    elapsed = perf_counter() - started
    return sum(scores), elapsed


def main() -> None:
    record_ids = [f"CASE-{number:04d}" for number in range(120)]
    for chunksize in (1, 5, 20):
        total, elapsed = run_with_chunks(record_ids, chunksize)
        print(f"chunksize={chunksize:<2} total={total} seconds={elapsed:.3f}")


if __name__ == "__main__":
    main()
```

The output will vary by machine. That is normal. Treat the numbers as local evidence for this workload, not as a law of Python.

## ⚠️ Common Mistakes

- Setting `max_workers` to a huge number because "parallel is faster."
- Timing one run and treating it as a universal conclusion.
- Forgetting that process startup can dominate small workloads.
- Sending large duplicated objects to every worker.
- Choosing a large `chunksize` when each item may take very different time.

## 💡 Reminder

Multiprocessing performance is workload-shaped. Measure the actual job with bounded scenarios before changing architecture.

## 🧼 Clean-Code Lens

- Cap default worker counts conservatively.
- Make worker count configurable for real tools.
- Keep benchmark scripts separate from production behavior.
- Print enough context to understand a timing result.
- Avoid comparing noisy timings with too many decimal places.

## 🧪 Practice Tasks

1. Change the number of fictional records from `120` to `30` and compare the timing shape.
2. Add `chunksize=40` and decide whether it helps on your machine.
3. Explain why one timing run is not enough for a permanent recommendation.
4. Write a comment that documents why the lesson caps workers at four.

## ✅ Knowledge Check

1. Why can too many process workers hurt performance?
2. What does `chunksize` change for `ProcessPoolExecutor.map()`?
3. Why might a very large chunk be bad when job durations vary?
4. Why is `os.process_cpu_count()` useful for worker defaults?
5. What should a benchmark report include besides the final number?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: startup, memory, serialization, scheduling, workload variation
  WATCH: local timing is evidence, not universal truth
END

PRACTICE
BEGIN
  MEASURE: same machine, bounded record counts, chunk variants
  RECORD: worker count, record count, chunksize, elapsed seconds
  AVOID: overclaiming from one run
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `Executor.map()`](https://docs.python.org/3.14/library/concurrent.futures.html#concurrent.futures.Executor.map)
- [Official Python 3.14 documentation: `os.process_cpu_count()`](https://docs.python.org/3.14/library/os.html#os.process_cpu_count)
- [Official Python 3.14 documentation: `time.perf_counter()`](https://docs.python.org/3.14/library/time.html#time.perf_counter)

## 🧭 Takeaways

- Worker count is a resource decision.
- `chunksize` can reduce overhead for many small process-pool jobs.
- Good performance reporting separates measured facts from recommendations.


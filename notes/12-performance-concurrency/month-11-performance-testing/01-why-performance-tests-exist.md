# Why Performance Tests Exist

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a performance test proves and what it does not prove.
- Distinguish correctness tests, profilers, benchmarks, load tests, and monitoring.
- Measure a small local workload with `time.perf_counter_ns()`.
- Write cautious performance notes that avoid false certainty.

## 🧠 Layman Explanation

A performance test is like timing a delivery route under known conditions. It does not prove every future delivery will take the same time, but it helps you compare routes, notice regressions, and ask better questions.

> Key mental model: a benchmark is evidence from one controlled workload, not a universal truth about all machines and users.

## 🌍 Why This Matters

Teams often hear vague complaints such as "the script is slow" or "the new version feels worse." Professional engineers need evidence before changing code. Performance testing gives the team a repeatable way to compare behavior while still admitting that hardware, background processes, data size, caches, and operating-system scheduling can affect the result.

| Tool | Main Question | Example Use |
|---|---|---|
| Correctness test | Does it produce the right result? | A summary count matches expected ticket totals. |
| Profiler | Where does time go? | `cProfile` shows which helper dominates runtime. |
| Benchmark | How long does this workload take here? | Repeated local timing for one summarizer. |
| Load test | What happens under many users or requests? | A staging API handles concurrent clients. |
| Monitoring | What happens in production over time? | Latency dashboards show real user impact. |

## 📚 Concept Walkthrough

Performance testing is useful when it has a clear workload, a repeatable measurement method, and a careful interpretation. The benchmark should name the operation, choose realistic input sizes, repeat the run, and report limits.

Bad performance testing starts with a conclusion. Good performance testing starts with a question:

- "Did this refactor make the local summarizer slower by more than 10%?"
- "Does batching reduce repeated fake service calls for this fixture?"
- "Does the optimized version still produce the same result?"

## 💻 Code Example: Time One Local Workload

```python
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(ticket_id=f"TICKET-{number:05d}", status=statuses[number % len(statuses)])
        for number in range(count)
    ]


def summarize_statuses(tickets: list[Ticket]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ticket in tickets:
        counts[ticket.status] = counts.get(ticket.status, 0) + 1
    return counts


def measure_once(ticket_count: int) -> int:
    tickets = build_tickets(ticket_count)
    started_ns = perf_counter_ns()
    summary = summarize_statuses(tickets)
    elapsed_ns = perf_counter_ns() - started_ns
    if sum(summary.values()) != ticket_count:
        raise AssertionError("summary lost tickets")
    return elapsed_ns


def main() -> None:
    elapsed_ns = measure_once(10_000)
    print(f"Local timing for fictional workload: {elapsed_ns:,} ns")
    print("Limit: one run is a smoke measurement, not a benchmark verdict.")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating one run as proof.
- Benchmarking broken code before checking correctness.
- Changing multiple variables at once, such as algorithm, input data, and hardware.
- Reporting local numbers as if they apply to every machine.
- Using real customer records, secrets, or production systems in beginner benchmarks.

## 💡 Reminder

Correctness comes first. A fast wrong answer is still wrong.

## 🧼 Clean-Code Lens

- Keep fixture generation separate from the function being measured.
- Validate inputs so benchmark failures are clear.
- Check the result before trusting the timing.
- Name the workload and input size in the report.
- Keep data fictional and local.

## 🧪 Practice Tasks

1. Change the ticket count to `1_000`, `10_000`, and `50_000`; write down how the result changes.
2. Add an `owner` field and summarize by owner instead of status.
3. Add a second implementation and verify both produce the same dictionary.
4. Write one sentence explaining why the single timing result is not enough for a final decision.

## ✅ Knowledge Check

1. What is the difference between a profiler and a benchmark?
2. Why should correctness be checked before timing?
3. What does `perf_counter_ns()` measure in this example?
4. Why should beginner performance examples use fictional local data?
5. Why is one timing run weak evidence?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: where time goes, how long workload takes, correctness first, high-resolution elapsed time, privacy, noise
  WATCH: benchmark evidence is local and limited
END

PRACTICE
BEGIN
  TRY: multiple sizes, owner field, second implementation, written limitation
  VERIFY: same output before comparing speed
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: The Python Profilers](https://docs.python.org/3.14/library/profile.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Performance tests answer a specific measurement question.
- Benchmarks need correctness checks, repeated samples, and honest limits.
- Local benchmark numbers are useful evidence, not universal promises.
- Safe performance lessons avoid private data and live systems.

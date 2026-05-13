# 06 - Profiled Script Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local script that profiles time and Python allocations.
- Produce a concise, privacy-safe performance report.
- Include deterministic tests for report-building behavior.
- Explain what the profile does and does not prove.

## 🧠 Layman Explanation

This capstone is a small professional profiling workflow. You will create fictional support-ticket records, run a report builder, collect time and memory evidence, and print a report that a reviewer could understand.

The goal is not to make a perfect benchmark. The goal is to practice a repeatable loop: define workload, collect evidence, state limits, recommend a next measurable step.

> Mental model: a useful profiling capstone turns local measurements into careful engineering notes.

## 🌍 Why This Matters

Backend, data, automation, and DevOps engineers often inherit scripts that are "slow" without a clear explanation. A profiling report helps the team decide whether to change an algorithm, reduce memory growth, split work into batches, or leave the code alone.

This capstone also models safe reporting: no real customer data, no network calls, no secrets, and no raw local paths in the final summary.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `Ticket` | Fictional local data | Avoid private data |
| `build_ticket_report()` | Workload under review | Profile a named operation |
| `profile_workload()` | `cProfile` and `tracemalloc` wrapper | Keep measurement code isolated |
| `build_performance_report()` | Reviewer-facing summary | Separate evidence and limits |
| `--test` mode | Deterministic checks | Keep examples verifiable |

## 💻 Complete Capstone

Save this as `profiled_script_report_capstone.py`. Run the demo with `python profiled_script_report_capstone.py`. Run tests with `python profiled_script_report_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import cProfile
import io
import pstats
import tracemalloc
from dataclasses import dataclass
from pstats import SortKey


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    owner: str
    minutes_open: int


@dataclass(frozen=True)
class ProfileResult:
    ticket_count: int
    report: str
    profiler_summary: str
    current_traced_bytes: int
    peak_traced_bytes: int


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            owner=f"agent-{number % 7}",
            minutes_open=10 + (number % 360),
        )
        for number in range(count)
    ]


def age_bucket(minutes_open: int) -> str:
    if minutes_open < 0:
        raise ValueError("minutes_open must not be negative")
    if minutes_open < 60:
        return "under-1-hour"
    if minutes_open < 240:
        return "same-day"
    return "needs-review"


def build_ticket_report(tickets: list[Ticket]) -> str:
    if not tickets:
        raise ValueError("at least one ticket is required")
    status_counts: dict[str, int] = {}
    bucket_counts: dict[str, int] = {}
    for ticket in tickets:
        status_counts[ticket.status] = status_counts.get(ticket.status, 0) + 1
        bucket = age_bucket(ticket.minutes_open)
        bucket_counts[bucket] = bucket_counts.get(bucket, 0) + 1

    lines = ["Ticket Report", "=============", "Statuses:"]
    lines.extend(f"- {status}: {count}" for status, count in sorted(status_counts.items()))
    lines.append("Age buckets:")
    lines.extend(f"- {bucket}: {count}" for bucket, count in sorted(bucket_counts.items()))
    return "\n".join(lines)


def profile_workload(ticket_count: int) -> ProfileResult:
    tickets = build_tickets(ticket_count)
    profiler = cProfile.Profile()
    tracemalloc.start()
    profiler.enable()
    report = build_ticket_report(tickets)
    profiler.disable()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats(SortKey.CUMULATIVE).print_stats(8)
    return ProfileResult(
        ticket_count=ticket_count,
        report=report,
        profiler_summary=stream.getvalue(),
        current_traced_bytes=current,
        peak_traced_bytes=peak,
    )


def build_performance_report(result: ProfileResult) -> str:
    if result.peak_traced_bytes < result.current_traced_bytes:
        raise ValueError("peak traced bytes must be at least current traced bytes")
    profile_lines = [
        line for line in result.profiler_summary.splitlines()
        if "function calls" in line or "build_ticket_report" in line or "age_bucket" in line
    ]
    profile_excerpt = "\n".join(profile_lines[:5]) or "No matching profiler rows found."
    return "\n".join(
        [
            "Profiled Script Report",
            "======================",
            f"Workload: fictional support-ticket report for {result.ticket_count} local rows.",
            "Observation: cProfile collected function-level timing for the report builder.",
            f"Observation: peak traced Python allocations were {result.peak_traced_bytes} bytes.",
            "Limit: these are local observations, not production guarantees.",
            "Recommendation: inspect repeated helper calls before changing architecture.",
            "",
            "Profiler excerpt:",
            profile_excerpt,
        ]
    )


def run_demo() -> int:
    result = profile_workload(5_000)
    print(build_performance_report(result))
    return 0


def test_build_tickets_rejects_bad_count() -> None:
    try:
        build_tickets(0)
    except ValueError as exc:
        assert "positive" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_age_bucket_boundaries() -> None:
    assert age_bucket(0) == "under-1-hour"
    assert age_bucket(59) == "under-1-hour"
    assert age_bucket(60) == "same-day"
    assert age_bucket(240) == "needs-review"


def test_build_ticket_report_requires_tickets() -> None:
    try:
        build_ticket_report([])
    except ValueError as exc:
        assert "ticket" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_build_ticket_report_includes_sections() -> None:
    report = build_ticket_report(build_tickets(12))
    assert "Statuses:" in report
    assert "Age buckets:" in report


def test_build_performance_report_includes_limits() -> None:
    result = ProfileResult(
        ticket_count=3,
        report="Ticket Report",
        profiler_summary="3 function calls\nbuild_ticket_report\nage_bucket",
        current_traced_bytes=10,
        peak_traced_bytes=20,
    )
    report = build_performance_report(result)
    assert "fictional" in report
    assert "local observations" in report
    assert "Recommendation" in report


def test_build_performance_report_rejects_invalid_memory() -> None:
    result = ProfileResult(
        ticket_count=3,
        report="Ticket Report",
        profiler_summary="",
        current_traced_bytes=30,
        peak_traced_bytes=20,
    )
    try:
        build_performance_report(result)
    except ValueError as exc:
        assert "peak" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def run_tests() -> int:
    test_build_tickets_rejects_bad_count()
    test_age_bucket_boundaries()
    test_build_ticket_report_requires_tickets()
    test_build_ticket_report_includes_sections()
    test_build_performance_report_includes_limits()
    test_build_performance_report_rejects_invalid_memory()
    print("6 tests passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a local profiled script report.")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Reporting raw private data | Privacy breach | Use fictional fixtures |
| Treating traced memory as all process memory | Misleading conclusion | State `tracemalloc` scope |
| Changing architecture from one profile | Unnecessary complexity | Recommend one measurable next step |
| Forgetting tests | Refactors can change behavior | Keep deterministic checks |

## 💡 Reminder

A profiler report should make the next engineering decision clearer, not louder.

## 🧼 Clean-Code Lens

- Keep fixture generation, workload logic, profiling, and reporting separate.
- Validate public function inputs.
- Use explicit `--test` mode for learner verification.
- Keep workload sizes bounded for local machines.
- Avoid network calls, secrets, and private data in profiling examples.

## 🧪 Practice Tasks

1. Add owner-count information to `build_ticket_report()`.
2. Add a test for `age_bucket(-1)`.
3. Reduce the demo workload and explain how that changes confidence.
4. Add one report line explaining what `tracemalloc` measures.

## ✅ Knowledge Check

1. What does the capstone workload measure?
2. Why does the final report mention fictional data?
3. Why does the script keep profiling code separate from report logic?
4. What does peak traced memory mean in this example?
5. Why is the recommendation written as a next step instead of a final verdict?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: owner counts, negative boundary, workload size confidence, traced Python allocations
  WATCH: keep the report privacy-safe and evidence-based
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: ticket report builder, privacy, separation of concerns, high-water mark, modest next action
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: The Python Profilers](https://docs.python.org/3.14/library/profile.html)
- [Python 3.14 Standard Library: `tracemalloc`](https://docs.python.org/3.14/library/tracemalloc.html)
- [Python 3.14 Standard Library: `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 Standard Library: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- The capstone profiles a named local workload.
- `cProfile` and `tracemalloc` answer different questions.
- Professional reports include evidence, limits, and next steps.
- Safe examples avoid private data and live systems.
- Tests protect behavior before and after performance changes.


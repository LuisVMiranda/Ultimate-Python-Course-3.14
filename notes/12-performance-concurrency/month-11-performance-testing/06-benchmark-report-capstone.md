# Benchmark Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local benchmark report for a fictional workload.
- Compare two implementations after confirming they produce the same result.
- Record repeated samples, medians, baseline comparisons, and a threshold decision.
- Write a privacy-safe JSON report under `generated/`.
- Test benchmark report logic deterministically with `unittest`.

## 🧠 Layman Explanation

This capstone is a small performance review meeting in code. You bring two implementations, a fictional workload, repeated measurements, a baseline rule, and a report that explains what the numbers do and do not prove.

> Key mental model: benchmark reports should help reviewers decide what to investigate next, not pretend the machine gave a final verdict.

## 🌍 Why This Matters

Backend, automation, data, desktop, and DevOps engineers all need performance judgment. A professional benchmark report protects the team from guessing, protects users from broken "optimizations," and protects the organization from privacy leaks in diagnostic artifacts.

| Capstone Part | Responsibility | Professional Reason |
|---|---|---|
| Fictional tickets | Local benchmark data | Avoids private production records. |
| Two summarizers | Behavior comparison | Ensures speed does not break correctness. |
| Harness | Warmups and repeated samples | Reduces first-run noise. |
| Threshold | Regression decision rule | Prevents moving the goalposts. |
| JSON report | Reviewable artifact | Keeps evidence structured. |
| Tests | Deterministic confidence | Verifies logic without asserting exact machine speed. |

## 📚 Concept Walkthrough

The capstone follows this workflow:

1. Build fictional ticket records.
2. Run both summarizers and confirm equal output.
3. Warm up the selected implementation.
4. Record repeated per-operation timings.
5. Compare the current median to a baseline with a 10% threshold.
6. Write a JSON report with evidence, limits, privacy notes, and next steps.
7. Test report logic separately from real timing values.

No code in this capstone calls the network, runs shell commands, reads secrets, scans private folders, or claims production performance.

## 💻 Code Example: Complete Capstone

Save this as `benchmark_report_capstone.py`. Run the demo with `python benchmark_report_capstone.py`. Run tests with `python benchmark_report_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from typing import Callable


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    owner: str
    priority: str


@dataclass(frozen=True)
class BenchmarkResult:
    workload: str
    input_size: int
    baseline_ns: int
    samples_ns: tuple[int, ...]
    median_ns: float
    best_ns: int
    worst_ns: int
    percent_change: float
    threshold_percent: float
    decision: str
    limitations: tuple[str, ...]
    next_step: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    owners = ("agent-a", "agent-b", "agent-c", "agent-d")
    priorities = ("low", "normal", "high")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            owner=owners[number % len(owners)],
            priority=priorities[number % len(priorities)],
        )
        for number in range(count)
    ]


def summarize_with_repeated_scans(tickets: list[Ticket]) -> dict[str, int]:
    statuses = sorted({ticket.status for ticket in tickets})
    return {
        status: sum(1 for ticket in tickets if ticket.status == status)
        for status in statuses
    }


def summarize_with_single_pass(tickets: list[Ticket]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for ticket in tickets:
        counts[ticket.status] = counts.get(ticket.status, 0) + 1
    return dict(sorted(counts.items()))


def verify_same_result(tickets: list[Ticket]) -> dict[str, int]:
    slow = summarize_with_repeated_scans(tickets)
    fast = summarize_with_single_pass(tickets)
    if slow != fast:
        raise AssertionError("summarizers disagree")
    return fast


def time_operation(operation: Callable[[], object], inner_loops: int) -> int:
    if inner_loops <= 0:
        raise ValueError("inner_loops must be positive")
    started_ns = perf_counter_ns()
    for _ in range(inner_loops):
        operation()
    return (perf_counter_ns() - started_ns) // inner_loops


def collect_samples(
    operation: Callable[[], object],
    *,
    warmups: int,
    repetitions: int,
    inner_loops: int,
) -> tuple[int, ...]:
    if warmups < 0 or repetitions <= 0:
        raise ValueError("warmups must be >= 0 and repetitions must be positive")
    for _ in range(warmups):
        operation()
    return tuple(time_operation(operation, inner_loops) for _ in range(repetitions))


def decide_status(
    baseline_ns: int,
    median_ns: float,
    samples_ns: tuple[int, ...],
    threshold_percent: float,
) -> tuple[float, str]:
    if baseline_ns <= 0 or threshold_percent <= 0:
        raise ValueError("baseline and threshold must be positive")
    if not samples_ns:
        raise ValueError("samples are required")
    best = min(samples_ns)
    worst = max(samples_ns)
    spread_percent = ((worst - best) / best) * 100 if best > 0 else 0.0
    percent_change = ((median_ns - baseline_ns) / baseline_ns) * 100
    if spread_percent > 40.0:
        return percent_change, "inconclusive"
    if percent_change > threshold_percent:
        return percent_change, "slower"
    if percent_change < -threshold_percent:
        return percent_change, "faster"
    return percent_change, "stable"


def build_benchmark_result(
    *,
    workload: str,
    input_size: int,
    baseline_ns: int,
    samples_ns: tuple[int, ...],
    threshold_percent: float = 10.0,
) -> BenchmarkResult:
    if input_size <= 0:
        raise ValueError("input_size must be positive")
    current_median = median(samples_ns)
    percent_change, decision = decide_status(baseline_ns, current_median, samples_ns, threshold_percent)
    return BenchmarkResult(
        workload=workload,
        input_size=input_size,
        baseline_ns=baseline_ns,
        samples_ns=samples_ns,
        median_ns=current_median,
        best_ns=min(samples_ns),
        worst_ns=max(samples_ns),
        percent_change=percent_change,
        threshold_percent=threshold_percent,
        decision=decision,
        limitations=(
            "Local benchmark samples are affected by hardware and background activity.",
            "Fictional records avoid private production data.",
            "This report supports investigation; it is not a production latency guarantee.",
        ),
        next_step="Rerun on a quiet machine and profile if the decision is slower or inconclusive.",
    )


def safe_generated_output(path: Path) -> Path:
    generated_root = Path("generated").resolve()
    resolved = path.resolve()
    if generated_root != resolved and generated_root not in resolved.parents:
        raise ValueError("output path must stay under generated/")
    return resolved


def write_report(path: Path, result: BenchmarkResult) -> Path:
    output_path = safe_generated_output(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = asdict(result)
    payload["privacy_note"] = "Uses fictional ticket records only; no secrets, URLs, or user paths."
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


def run_demo(output: Path) -> Path:
    tickets = build_tickets(2_000)
    expected = verify_same_result(tickets)
    if sum(expected.values()) != len(tickets):
        raise AssertionError("summary count mismatch")
    operation = lambda: summarize_with_single_pass(tickets)
    samples = collect_samples(operation, warmups=2, repetitions=5, inner_loops=20)
    baseline_ns = max(1, int(median(samples) * 1.05))
    result = build_benchmark_result(
        workload="fictional-ticket-status-summary",
        input_size=len(tickets),
        baseline_ns=baseline_ns,
        samples_ns=samples,
    )
    return write_report(output, result)


class BenchmarkCapstoneTests(unittest.TestCase):
    def test_build_tickets_rejects_invalid_count(self) -> None:
        with self.assertRaises(ValueError):
            build_tickets(0)

    def test_summarizers_match(self) -> None:
        tickets = build_tickets(24)
        self.assertEqual(summarize_with_repeated_scans(tickets), summarize_with_single_pass(tickets))

    def test_collect_samples_rejects_bad_repetition_count(self) -> None:
        with self.assertRaises(ValueError):
            collect_samples(lambda: 1, warmups=0, repetitions=0, inner_loops=1)

    def test_decision_marks_stable_change(self) -> None:
        result = build_benchmark_result(
            workload="unit-workload",
            input_size=10,
            baseline_ns=100,
            samples_ns=(101, 102, 103, 102, 101),
        )
        self.assertEqual(result.decision, "stable")

    def test_decision_marks_slower_change(self) -> None:
        result = build_benchmark_result(
            workload="unit-workload",
            input_size=10,
            baseline_ns=100,
            samples_ns=(120, 121, 122, 123, 124),
        )
        self.assertEqual(result.decision, "slower")

    def test_noisy_samples_are_inconclusive(self) -> None:
        result = build_benchmark_result(
            workload="unit-workload",
            input_size=10,
            baseline_ns=100,
            samples_ns=(100, 180, 110, 175, 120),
        )
        self.assertEqual(result.decision, "inconclusive")

    def test_safe_generated_output_rejects_external_path(self) -> None:
        with self.assertRaises(ValueError):
            safe_generated_output(Path("../outside-report.json"))

    def test_write_report_creates_privacy_safe_payload(self) -> None:
        output = Path("generated/month11-benchmark-report/test-report.json")
        if output.exists():
            output.unlink()
        result = build_benchmark_result(
            workload="unit-workload",
            input_size=10,
            baseline_ns=100,
            samples_ns=(90, 91, 92, 93, 94),
        )
        written = write_report(output, result)
        payload = json.loads(written.read_text(encoding="utf-8"))
        self.assertIn("privacy_note", payload)
        self.assertEqual(payload["workload"], "unit-workload")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a local benchmark report for a fictional workload.")
    parser.add_argument("--output", default="generated/month11-benchmark-report/report.json")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        program = unittest.main(argv=["benchmark-capstone-tests"], exit=False)
        if not program.result.wasSuccessful():
            raise SystemExit(1)
        return

    output = run_demo(Path(args.output))
    print(f"Wrote benchmark report to {output}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Optimizing before verifying both implementations return the same result.
- Comparing current results to a baseline from a different workload.
- Treating noisy samples as a clear win or failure.
- Writing reports outside the generated artifact folder.
- Including private production data or machine-specific secrets.
- Turning a benchmark report into a rewrite plan without profiling.

## 💡 Reminder

The report should make the next investigation sharper, not make the engineer sound more certain than the data allows.

## 🧼 Clean-Code Lens

- Keep fixture generation, summarizers, timing, decision logic, and output writing separate.
- Use dataclasses for structured evidence.
- Validate generated output paths.
- Test decision logic with fixed samples.
- Keep real timing assertions out of deterministic unit tests.

## 🧪 Practice Tasks

1. Add a priority-count summarizer and verify both implementations still agree.
2. Add a `sample_spread_percent` field to the JSON report.
3. Add a command-line argument for `--threshold-percent`.
4. Add a report note that says when profiling should happen next.
5. Reduce `inner_loops` and explain how that affects confidence.

## ✅ Knowledge Check

1. Why does the capstone compare both summarizers before timing?
2. Why is `baseline_ns` required?
3. What causes the decision to become `inconclusive`?
4. Why does the report stay under `generated/`?
5. Why do the tests avoid asserting exact benchmark durations?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: correctness first, previous comparison point, high spread, contained artifacts, machine-dependent timing
  WATCH: deterministic tests check logic, not local CPU speed
END

PRACTICE
BEGIN
  ADD: priority count, spread field, threshold argument, profiling note
  EXPLAIN: fewer loops can make short timings noisier
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: `statistics`](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: `timeit`](https://docs.python.org/3.14/library/timeit.html)

## 🧭 Takeaways

- Benchmark reports must start with correct behavior.
- Repeated samples and thresholds make comparisons reviewable.
- Noisy results deserve an inconclusive decision.
- Safe reports avoid private data and stay in contained artifact folders.
- Deterministic tests protect report logic even when timings vary by machine.

# Reporting Performance Results Safely

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write performance reports that separate evidence, limits, and recommendations.
- Avoid leaking private data, secrets, local paths, or production details.
- Report benchmark samples without claiming too much.
- Explain why report logic should be tested separately from timing values.

## 🧠 Layman Explanation

A performance report is not a victory speech. It is a careful lab note: what you measured, what happened, what might be wrong with the measurement, and what the team should do next.

> Key mental model: a safe report makes the next decision clearer without exposing sensitive information or overselling the result.

## 🌍 Why This Matters

Performance work often crosses security, privacy, and product boundaries. A careless report might include real customer IDs, local usernames, access tokens, production URLs, or private code names. It might also claim "50% faster" from a tiny local run that does not represent production.

| Report Section | Should Include | Should Avoid |
|---|---|---|
| Workload | Fictional name, input size, operation | Customer data, secrets, private file paths |
| Evidence | Samples, median, baseline, threshold | Cherry-picked claims |
| Limits | Machine/local/noise caveats | Fake certainty |
| Decision | Stable, faster, slower, inconclusive | Emotional language |
| Next step | One measurable action | A giant rewrite without evidence |

## 📚 Concept Walkthrough

The report should be structured so reviewers can audit the conclusion. A useful beginner format is:

1. Workload name and input size.
2. Baseline and current samples.
3. Median, best, worst, threshold, and decision.
4. Limitations.
5. Recommended next step.
6. Privacy note.

The report builder can be tested deterministically by feeding it fixed sample data. You should not test that timing numbers are always the same; machines are noisy.

## 💻 Code Example: Build a Safe Text Report

```python
from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class BenchmarkReport:
    workload: str
    input_size: int
    baseline_ns: int
    samples_ns: tuple[int, ...]
    threshold_percent: float
    decision: str


def percent_change(baseline_ns: int, current_ns: float) -> float:
    if baseline_ns <= 0:
        raise ValueError("baseline must be positive")
    return ((current_ns - baseline_ns) / baseline_ns) * 100


def build_text_report(report: BenchmarkReport) -> str:
    if not report.samples_ns:
        raise ValueError("samples are required")
    current_median = median(report.samples_ns)
    change = percent_change(report.baseline_ns, current_median)
    return "\n".join(
        [
            "Benchmark Report",
            "================",
            f"Workload: {report.workload}",
            f"Input size: {report.input_size} fictional records",
            f"Baseline: {report.baseline_ns} ns/op",
            f"Current median: {current_median:.0f} ns/op",
            f"Change: {change:.2f}%",
            f"Threshold: {report.threshold_percent:.2f}%",
            f"Decision: {report.decision}",
            f"Samples: {list(report.samples_ns)}",
            "Limit: local benchmark samples are not production guarantees.",
            "Privacy: report uses fictional labels and no secrets.",
            "Next step: rerun on a quiet machine before making a large refactor.",
        ]
    )


def main() -> None:
    report = BenchmarkReport(
        workload="fictional-ticket-summary",
        input_size=10_000,
        baseline_ns=45_000,
        samples_ns=(44_000, 45_500, 44_700, 45_100, 44_900),
        threshold_percent=10.0,
        decision="stable",
    )
    print(build_text_report(report))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Including real customer records in reports.
- Logging secrets, tokens, URLs, or local usernames.
- Reporting only the one sample that supports your preferred conclusion.
- Saying "production is fixed" after a local benchmark.
- Testing exact timing numbers instead of report-building rules.

## 💡 Reminder

A safe performance report is useful, reviewable, and modest.

## 🧼 Clean-Code Lens

- Use structured report data.
- Validate required fields.
- Keep report text deterministic.
- Test the report builder with fixed sample data.
- Keep machine-dependent timing separate from deterministic formatting logic.

## 🧪 Practice Tasks

1. Add a `machine_note` field that says "local learner laptop" without naming the user or device.
2. Add a `sample_count` line to the report.
3. Add a warning when the decision is `inconclusive`.
4. Write a deterministic test plan for `build_text_report()` without asserting exact real timings.

## ✅ Knowledge Check

1. What belongs in the evidence section of a benchmark report?
2. Why should the report include limitations?
3. What private information should be kept out?
4. Why should report logic be tested separately from timing values?
5. What makes a next step measurable?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: samples median baseline threshold, honesty, secrets customer data paths, deterministic formatting, rerun profile compare
  WATCH: safe report means privacy-safe and claim-safe
END

PRACTICE
BEGIN
  ADD: machine note, sample count, inconclusive warning
  TEST: fixed data, expected text sections, no exact timing assertion
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `statistics`](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Reports must show evidence, limits, and next steps.
- Privacy-safe reporting avoids real data, secrets, and sensitive paths.
- Benchmark conclusions should be modest and auditable.
- Deterministic report logic can be tested even when timing values vary.

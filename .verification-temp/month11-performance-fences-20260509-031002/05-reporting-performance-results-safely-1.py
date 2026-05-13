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

from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class BenchmarkDecision:
    baseline_ns: float
    current_median_ns: float
    percent_change: float
    threshold_percent: float
    status: str


def sample_spread_percent(samples_ns: list[int]) -> float:
    if not samples_ns:
        raise ValueError("samples are required")
    best = min(samples_ns)
    worst = max(samples_ns)
    if best <= 0:
        raise ValueError("samples must be positive")
    return ((worst - best) / best) * 100


def classify_change(
    baseline_ns: float,
    current_samples_ns: list[int],
    *,
    threshold_percent: float = 10.0,
    max_spread_percent: float = 25.0,
) -> BenchmarkDecision:
    if baseline_ns <= 0 or threshold_percent <= 0:
        raise ValueError("baseline and threshold must be positive")
    spread = sample_spread_percent(current_samples_ns)
    current_median = median(current_samples_ns)
    percent_change = ((current_median - baseline_ns) / baseline_ns) * 100

    if spread > max_spread_percent:
        status = "inconclusive"
    elif percent_change > threshold_percent:
        status = "slower"
    elif percent_change < -threshold_percent:
        status = "faster"
    else:
        status = "stable"

    return BenchmarkDecision(
        baseline_ns=baseline_ns,
        current_median_ns=current_median,
        percent_change=percent_change,
        threshold_percent=threshold_percent,
        status=status,
    )


def main() -> None:
    decision = classify_change(50_000, [52_000, 53_000, 54_000, 52_500, 53_500])
    print(decision)
    print("Decision is based on the threshold and visible sample spread.")


if __name__ == "__main__":
    main()

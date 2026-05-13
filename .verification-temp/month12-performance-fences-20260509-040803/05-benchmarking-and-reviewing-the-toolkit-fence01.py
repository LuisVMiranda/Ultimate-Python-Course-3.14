from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class ReviewDecision:
    median_ns: float
    spread_percent: float
    decision: str
    next_step: str


def review_samples(samples_ns: tuple[int, ...], baseline_ns: int, threshold_percent: float) -> ReviewDecision:
    if not samples_ns or baseline_ns <= 0 or threshold_percent <= 0:
        raise ValueError("samples, baseline, and threshold are required")
    best = min(samples_ns)
    worst = max(samples_ns)
    current_median = median(samples_ns)
    spread_percent = ((worst - best) / best) * 100 if best else 0.0
    change_percent = ((current_median - baseline_ns) / baseline_ns) * 100
    if spread_percent > 40:
        return ReviewDecision(current_median, spread_percent, "inconclusive", "rerun on a quieter machine")
    if change_percent > threshold_percent:
        return ReviewDecision(current_median, spread_percent, "slower", "profile the slow path before optimizing")
    if change_percent < -threshold_percent:
        return ReviewDecision(current_median, spread_percent, "faster", "verify correctness and document the tradeoff")
    return ReviewDecision(current_median, spread_percent, "stable", "keep the simpler design unless profiling says otherwise")


if __name__ == "__main__":
    print(review_samples((100, 102, 101, 103, 102), baseline_ns=100, threshold_percent=10))
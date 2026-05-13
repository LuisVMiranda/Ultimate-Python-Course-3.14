from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from statistics import fmean, stdev


DELIVERY_MINUTES = [28, 31, 35, 30, 33, 29, 37, 32, 34, 30]


@dataclass(frozen=True)
class MeanInterval:
    count: int
    mean: float
    standard_error: float
    lower: float
    upper: float
    caveat: str


def estimate_mean_interval(values: list[float], z_value: float = 1.96) -> MeanInterval:
    if len(values) < 2:
        raise ValueError("At least two values are required for this interval.")
    clean_values = [float(value) for value in values]
    if any(value < 0 for value in clean_values):
        raise ValueError("Durations cannot be negative.")

    average = fmean(clean_values)
    sample_stdev = stdev(clean_values)
    standard_error = sample_stdev / sqrt(len(clean_values))
    margin = z_value * standard_error
    return MeanInterval(
        count=len(clean_values),
        mean=round(average, 2),
        standard_error=round(standard_error, 3),
        lower=round(average - margin, 2),
        upper=round(average + margin, 2),
        caveat="Approximate interval; interpret with sampling and distribution assumptions.",
    )


def explain_interval(interval: MeanInterval) -> str:
    return (
        f"The sample average is {interval.mean:.2f} minutes across {interval.count} deliveries. "
        f"Using a simple 95% normal approximation, the estimated mean is roughly between "
        f"{interval.lower:.2f} and {interval.upper:.2f} minutes. Caveat: {interval.caveat}"
    )


if __name__ == "__main__":
    result = estimate_mean_interval(DELIVERY_MINUTES)
    print(explain_interval(result))

from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean, median, quantiles, stdev


RESPONSE_MINUTES = [22, 25, 27, 29, 30, 31, 34, 38, 90]


@dataclass(frozen=True)
class SpreadReport:
    count: int
    mean: float
    median: float
    minimum: float
    maximum: float
    standard_deviation: float
    q1: float
    q3: float
    iqr: float
    outliers: tuple[float, ...]


def validate_numbers(values: list[float]) -> None:
    if len(values) < 2:
        raise ValueError("At least two numeric values are required.")
    if any(value < 0 for value in values):
        raise ValueError("Durations cannot be negative.")


def summarize_spread(values: list[float]) -> SpreadReport:
    validate_numbers(values)
    ordered = sorted(float(value) for value in values)
    q1, _, q3 = quantiles(ordered, n=4, method="inclusive")
    iqr = q3 - q1
    low_fence = q1 - 1.5 * iqr
    high_fence = q3 + 1.5 * iqr
    flagged = tuple(value for value in ordered if value < low_fence or value > high_fence)

    return SpreadReport(
        count=len(ordered),
        mean=round(fmean(ordered), 2),
        median=round(median(ordered), 2),
        minimum=ordered[0],
        maximum=ordered[-1],
        standard_deviation=round(stdev(ordered), 2),
        q1=round(q1, 2),
        q3=round(q3, 2),
        iqr=round(iqr, 2),
        outliers=flagged,
    )


def explain_spread(report: SpreadReport) -> str:
    message = (
        f"{report.count} response times range from {report.minimum:.0f} to "
        f"{report.maximum:.0f} minutes. The median is {report.median:.0f} minutes, "
        f"and the standard deviation is {report.standard_deviation:.2f} minutes."
    )
    if report.outliers:
        message += f" Review flagged values before excluding them: {report.outliers}."
    return message


if __name__ == "__main__":
    spread = summarize_spread(RESPONSE_MINUTES)
    print(explain_spread(spread))

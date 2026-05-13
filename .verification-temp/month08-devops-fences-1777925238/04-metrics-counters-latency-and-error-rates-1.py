from dataclasses import dataclass
import statistics
import unittest


@dataclass(frozen=True)
class RequestSample:
    operation: str
    status: str
    duration_ms: int


@dataclass(frozen=True)
class MetricSummary:
    request_count: int
    error_count: int
    error_rate: float
    average_latency_ms: float
    p95_latency_ms: int


def percentile_nearest_rank(values: list[int], percentile: int) -> int:
    if not values:
        return 0
    if percentile < 1 or percentile > 100:
        raise ValueError("percentile must be from 1 to 100")
    ordered = sorted(values)
    rank = max(1, round((percentile / 100) * len(ordered)))
    return ordered[rank - 1]


def summarize_metrics(samples: list[RequestSample]) -> MetricSummary:
    count = len(samples)
    if count == 0:
        return MetricSummary(0, 0, 0.0, 0.0, 0)
    durations = [sample.duration_ms for sample in samples]
    error_count = sum(1 for sample in samples if sample.status != "ok")
    return MetricSummary(
        request_count=count,
        error_count=error_count,
        error_rate=error_count / count,
        average_latency_ms=statistics.fmean(durations),
        p95_latency_ms=percentile_nearest_rank(durations, 95),
    )


def classify_metric_health(summary: MetricSummary) -> str:
    if summary.request_count == 0:
        return "unknown"
    if summary.error_rate >= 0.10 or summary.p95_latency_ms >= 1000:
        return "unhealthy"
    if summary.error_rate >= 0.03 or summary.p95_latency_ms >= 500:
        return "degraded"
    return "healthy"


class MetricSummaryTests(unittest.TestCase):
    def test_summary_calculates_error_rate_and_latency(self) -> None:
        samples = [
            RequestSample("checkout", "ok", 120),
            RequestSample("checkout", "ok", 180),
            RequestSample("checkout", "failed", 900),
            RequestSample("checkout", "ok", 240),
        ]
        summary = summarize_metrics(samples)
        self.assertEqual(summary.request_count, 4)
        self.assertEqual(summary.error_count, 1)
        self.assertAlmostEqual(summary.error_rate, 0.25)
        self.assertEqual(summary.p95_latency_ms, 900)
        self.assertEqual(classify_metric_health(summary), "unhealthy")

    def test_empty_samples_are_unknown_not_healthy(self) -> None:
        summary = summarize_metrics([])
        self.assertEqual(summary.request_count, 0)
        self.assertEqual(classify_metric_health(summary), "unknown")


if __name__ == "__main__":
    unittest.main()

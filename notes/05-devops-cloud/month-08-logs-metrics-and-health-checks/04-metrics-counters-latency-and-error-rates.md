# 04 - Metrics: Counters, Latency, And Error Rates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain metrics as numbers that summarize service behavior.
- Calculate request counts, error rates, and latency summaries.
- Avoid misleading averages by checking percentiles.
- Keep metric calculations small, testable, and bounded.

## 🧠 Layman Explanation

Metrics are the scoreboard for a service. A log can tell you that one request failed. A metric can tell you whether failures are becoming common.

If one customer says checkout is slow, logs help you inspect that customer's request. If the whole checkout service is slow, metrics help you see the pattern quickly.

> Mental model: logs tell stories; metrics show trends.

## 🌍 Why This Matters

Operations teams use metrics to decide when to investigate, alert, rollback, scale, or wait. The exact tools vary, but the beginner math stays familiar: count events, measure durations, divide errors by total requests, and compare the result to a threshold.

| Metric | Plain Meaning | Operational Use |
|---|---|---|
| Request count | How many operations happened | Traffic volume |
| Error rate | What fraction failed | Alerting and rollback decisions |
| Average latency | Typical duration | Rough performance signal |
| P95 latency | Slow experience boundary | User-facing responsiveness |
| Saturation | How full a resource is | Capacity planning |

This lesson calculates metrics from a local list so the idea stays visible.

## 📚 Concept Walkthrough

A metric is only useful when its meaning is clear. `errors=12` is incomplete without a time window, operation, and total request count. `latency=500` is incomplete without units.

For beginner dashboards, prefer a small number of metrics that answer direct questions:

1. Is traffic present?
2. Are failures increasing?
3. Is the service slow for many users?
4. Is the data complete enough to trust?

## 💻 Code Example

This example calculates error rate, average latency, and a simple percentile from local request samples.

```python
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
```

## ⚠️ Common Mistakes

- Reporting an error count without total request count.
- Mixing milliseconds and seconds in the same report.
- Treating an empty data set as healthy.
- Looking only at average latency when a small group of users is suffering.
- Creating too many metrics before deciding which decisions they support.

## 💡 Reminder

A metric should have a name, unit, time window, and reason to exist.

## 🧼 Clean-Code Lens

- Keep metric formulas in pure functions.
- Return structured summaries instead of loose tuples.
- Handle empty input explicitly.
- Use clear threshold names when the rules grow.
- Test boundary cases such as zero requests and high latency.

## 🧪 Practice Tasks

1. Add a `success_rate` field to `MetricSummary`.
2. Change the degraded latency threshold to 750 ms and update the tests.
3. Group samples by `operation` and summarize each operation separately.
4. Add a check that rejects negative durations.
5. Explain why an empty sample set is `unknown`.

## ✅ Knowledge Check

1. Why is error rate more useful than error count by itself?
2. What does P95 latency try to show?
3. Which function handles an empty sample list?
4. Why should metric units be explicit?
5. What status does the example return when there are no requests?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: errors divided by total requests
  WATCH: slow boundary for most users, not just average
  CONSIDER: summarize_metrics, zero-count branch
  WATCH: milliseconds versus seconds
  CONSIDER: unknown, not healthy
END
```

## 🔗 Resources

- [Official Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Google Site Reliability Engineering: monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)
- [OpenTelemetry metrics documentation](https://opentelemetry.io/docs/concepts/signals/metrics/)

## 🧭 Takeaways

- Metrics summarize behavior so teams can spot trends.
- Error rate needs both failures and total volume.
- Latency summaries should include more than a simple average.

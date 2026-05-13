# 05 - Health Checks, SLOs, And Dashboard Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain health checks, readiness, and liveness.
- Describe an SLO in beginner-friendly terms.
- Design a small dashboard contract for service status.
- Evaluate health-check payloads without contacting a live service.

## 🧠 Layman Explanation

A health check is a quick status answer from a service. It should tell automation whether the service can do useful work right now.

A liveness check asks, "Is the process alive?" A readiness check asks, "Should this process receive real traffic?" A process can be alive but not ready if it cannot reach a required database or has not loaded configuration yet.

An SLO, or service level objective, is a target for reliability. In plain language, it says, "We expect the service to meet this level of behavior over this time window."

> Mental model: health checks guide immediate routing; SLOs judge reliability over time.

## 🌍 Why This Matters

Deployments, load balancers, container orchestrators, and human operators all need clear service status. A vague dashboard that always says "green" is dangerous. A dashboard that explains status with a small number of trusted fields is useful.

| Contract Part | Meaning | Example |
|---|---|---|
| Liveness | Process is running | HTTP handler can respond |
| Readiness | Service can handle traffic | Required dependency is available |
| Dependency status | External requirement state | `database: ok` |
| SLO target | Reliability goal | `99.5% successful requests` |
| Dashboard status | Human summary | `healthy`, `degraded`, `unhealthy` |

This lesson evaluates health data from dictionaries so you can focus on the contract before adding servers or cloud tools.

## 📚 Concept Walkthrough

Health-check payloads should be small and stable. They are not logs, traces, or full diagnostics. They answer operational yes/no questions and include enough context for the next step.

A beginner-friendly payload might include:

- `service`
- `status`
- `checks`
- `generated_at`
- `version`

Avoid including secrets, raw connection strings, customer data, or giant exception traces.

## 💻 Code Example

This example evaluates a local health-check payload and combines it with SLO-style metric thresholds.

```python
from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class ServiceObjective:
    max_error_rate: float
    max_p95_latency_ms: int


@dataclass(frozen=True)
class HealthEvaluation:
    status: str
    reasons: tuple[str, ...]


def evaluate_checks(checks: dict[str, str]) -> list[str]:
    issues: list[str] = []
    required = {"process", "config", "database"}
    missing = sorted(required - set(checks))
    if missing:
        issues.append(f"missing checks: {', '.join(missing)}")
    for name, status in sorted(checks.items()):
        if status not in {"ok", "degraded", "failed"}:
            issues.append(f"{name} has unknown status {status}")
        elif status == "failed":
            issues.append(f"{name} failed")
        elif status == "degraded":
            issues.append(f"{name} degraded")
    return issues


def evaluate_service_health(
    checks: dict[str, str],
    error_rate: float,
    p95_latency_ms: int,
    objective: ServiceObjective,
) -> HealthEvaluation:
    reasons = evaluate_checks(checks)
    if error_rate > objective.max_error_rate:
        reasons.append("error rate is above objective")
    if p95_latency_ms > objective.max_p95_latency_ms:
        reasons.append("p95 latency is above objective")
    if any("failed" in reason or "missing" in reason for reason in reasons):
        return HealthEvaluation("unhealthy", tuple(reasons))
    if reasons:
        return HealthEvaluation("degraded", tuple(reasons))
    return HealthEvaluation("healthy", ())


class HealthContractTests(unittest.TestCase):
    def test_healthy_payload_passes(self) -> None:
        evaluation = evaluate_service_health(
            checks={"process": "ok", "config": "ok", "database": "ok"},
            error_rate=0.01,
            p95_latency_ms=220,
            objective=ServiceObjective(max_error_rate=0.05, max_p95_latency_ms=500),
        )
        self.assertEqual(evaluation.status, "healthy")
        self.assertEqual(evaluation.reasons, ())

    def test_failed_dependency_is_unhealthy(self) -> None:
        evaluation = evaluate_service_health(
            checks={"process": "ok", "config": "ok", "database": "failed"},
            error_rate=0.01,
            p95_latency_ms=220,
            objective=ServiceObjective(max_error_rate=0.05, max_p95_latency_ms=500),
        )
        self.assertEqual(evaluation.status, "unhealthy")
        self.assertIn("database failed", evaluation.reasons)

    def test_slo_breach_without_failed_check_is_degraded(self) -> None:
        evaluation = evaluate_service_health(
            checks={"process": "ok", "config": "ok", "database": "ok"},
            error_rate=0.06,
            p95_latency_ms=450,
            objective=ServiceObjective(max_error_rate=0.05, max_p95_latency_ms=500),
        )
        self.assertEqual(evaluation.status, "degraded")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Treating liveness and readiness as the same check.
- Returning `healthy` when a required dependency is missing from the payload.
- Publishing secrets or connection strings in health responses.
- Calling too many slow dependencies inside a health check.
- Defining SLOs that no dashboard or alert can measure.

## 💡 Reminder

A health check should be fast, boring, stable, and safe to expose to the intended operational audience.

## 🧼 Clean-Code Lens

- Keep health evaluation rules separate from transport code.
- Represent objectives with named fields.
- Treat missing required checks as real issues.
- Use explicit status values.
- Test healthy, degraded, and unhealthy branches.

## 🧪 Practice Tasks

1. Add a `cache` dependency and decide whether it is required.
2. Add a warning for `p95_latency_ms` close to the objective.
3. Write a test for an unknown status value.
4. Explain the difference between "alive" and "ready" using a restaurant analogy.
5. Draft a small JSON payload for a health endpoint.

## ✅ Knowledge Check

1. What is the difference between liveness and readiness?
2. Why should missing required checks make a service unhealthy?
3. What does an SLO describe?
4. Which function turns check and metric evidence into a dashboard status?
5. Why should health payloads avoid secrets?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: process alive versus ready for traffic
  WATCH: missing evidence means unsafe routing decision
  CONSIDER: reliability target, time window, measurable behavior
  WATCH: evaluate_service_health
  CONSIDER: exposure risk, logs, dashboards, dependency details
END
```

## 🔗 Resources

- [Official Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Google Site Reliability Engineering: service level objectives](https://sre.google/workbook/implementing-slos/)
- [Kubernetes documentation: liveness, readiness, and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/)

## 🧭 Takeaways

- Health checks guide immediate operational decisions.
- SLOs describe reliability expectations over time.
- A dashboard contract should be small, measurable, and safe to share.

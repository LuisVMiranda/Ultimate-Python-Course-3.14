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

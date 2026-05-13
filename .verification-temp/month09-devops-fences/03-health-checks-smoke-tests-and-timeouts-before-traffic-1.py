from dataclasses import dataclass


@dataclass(frozen=True)
class ProbeResult:
    name: str
    ok: bool
    elapsed_seconds: float
    detail: str


def evaluate_health_gate(results: list[ProbeResult], timeout_budget: float) -> str:
    if not results:
        return "blocked:no checks ran"

    slow = [result.name for result in results if result.elapsed_seconds > timeout_budget]
    failed = [result.name for result in results if not result.ok]

    if slow:
        return "blocked:timeout " + ",".join(sorted(slow))
    if failed:
        return "blocked:failed " + ",".join(sorted(failed))
    return "ready"


checks = [
    ProbeResult("startup", True, 0.2, "process responded"),
    ProbeResult("version", True, 0.1, "2026.05.04"),
    ProbeResult("readiness", False, 0.3, "database unavailable"),
]

print(evaluate_health_gate(checks, timeout_budget=1.0))
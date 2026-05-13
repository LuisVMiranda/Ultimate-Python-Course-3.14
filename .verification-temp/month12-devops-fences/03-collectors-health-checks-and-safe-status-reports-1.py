from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Resource:
    resource_id: str
    kind: str
    owner: str
    public: bool


@dataclass(frozen=True)
class HealthCheck:
    name: str
    ok: bool
    latency_ms: int


def load_resources(path: Path, max_resources: int) -> list[Resource]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("resources file must contain a JSON list")
    if len(payload) > max_resources:
        raise ValueError("resource file exceeds configured maximum")

    resources: list[Resource] = []
    for item in payload:
        resources.append(
            Resource(
                resource_id=str(item["resource_id"]),
                kind=str(item["kind"]),
                owner=str(item.get("owner", "unknown")),
                public=bool(item.get("public", False)),
            )
        )
    return resources


def load_health_checks(path: Path) -> list[HealthCheck]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    checks: list[HealthCheck] = []
    for item in payload:
        checks.append(
            HealthCheck(
                name=str(item["name"]),
                ok=bool(item["ok"]),
                latency_ms=int(item.get("latency_ms", 0)),
            )
        )
    return checks


def summarize_status(resources: list[Resource], checks: list[HealthCheck]) -> dict[str, object]:
    public_resources = [resource for resource in resources if resource.public]
    failed_checks = [check for check in checks if not check.ok]
    slow_checks = [check for check in checks if check.latency_ms > 1_000]

    if failed_checks:
        status = "unhealthy"
    elif public_resources or slow_checks:
        status = "degraded"
    else:
        status = "healthy"

    return {
        "status": status,
        "resource_count": len(resources),
        "public_resource_count": len(public_resources),
        "failed_checks": [check.name for check in failed_checks],
        "slow_checks": [check.name for check in slow_checks],
    }


def render_markdown(service_name: str, environment: str, summary: dict[str, object]) -> str:
    lines = [
        f"# Cloud Operations Status: {service_name}",
        "",
        f"- Environment: `{environment}`",
        f"- Status: `{summary['status']}`",
        f"- Resources reviewed: `{summary['resource_count']}`",
        f"- Public resources: `{summary['public_resource_count']}`",
        "",
        "## Follow-Up",
    ]
    failed = summary["failed_checks"]
    if failed:
        lines.append(f"- Inspect failed checks: {', '.join(str(item) for item in failed)}")
    else:
        lines.append("- No failed local fixture checks detected.")
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    base = Path(".verification-temp/month12-lesson03")
    base.mkdir(parents=True, exist_ok=True)
    (base / "resources.json").write_text(
        json.dumps([
            {"resource_id": "vm-001", "kind": "compute", "owner": "platform", "public": False},
            {"resource_id": "lb-001", "kind": "load-balancer", "owner": "web", "public": True},
        ]),
        encoding="utf-8",
    )
    (base / "health.json").write_text(
        json.dumps([
            {"name": "api-ready", "ok": True, "latency_ms": 120},
            {"name": "worker-heartbeat", "ok": True, "latency_ms": 1400},
        ]),
        encoding="utf-8",
    )

    resources = load_resources(base / "resources.json", max_resources=10)
    checks = load_health_checks(base / "health.json")
    summary = summarize_status(resources, checks)
    print(render_markdown("orders-api", "staging", summary))
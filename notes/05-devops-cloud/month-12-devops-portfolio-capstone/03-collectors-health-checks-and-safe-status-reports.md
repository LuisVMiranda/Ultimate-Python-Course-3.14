# Collectors, Health Checks, and Safe Status Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read fake cloud inventory and service health fixtures.
- Convert raw records into stable status summaries.
- Use bounded collection rules to avoid runaway scans.
- Render reports that are useful without exposing private details.

## 🧠 Layman Explanation

A collector is a careful note-taker. It does not decide everything by itself. It gathers a limited amount of information, checks whether the information has the expected shape, and hands the facts to another part of the program.

In this capstone, collectors read local files instead of cloud APIs. The skill still transfers: real cloud collectors also need pagination limits, timeouts, validation, and clear report contracts.

> Key mental model: collection should be boring, bounded, and easy to verify.

## 🌍 Why This Matters

Operations reports are only useful when they are repeatable. If one run scans ten resources and the next run accidentally scans ten thousand, the tool becomes risky. If a report mixes private identifiers with public screenshots, the portfolio becomes unsafe.

A safe status report answers practical questions: What service was reviewed? How many resources were seen? Which checks failed? What should an operator inspect next?

## 📚 Concept Walkthrough

| Data Source | Collector Job | Report Output |
|---|---|---|
| `resources.json` | Read bounded fake resource records | Count by type and risk |
| `health.json` | Read service check results | Overall status and failed checks |
| `config.json` | Provide environment and limits | Report heading and run context |
| Report renderer | Format facts | Markdown and JSON |

## 💻 Code Example

```python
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
```

The status rules are intentionally simple: failed checks are worse than slow checks, and public resources deserve review even when checks pass.

## ⚠️ Common Mistakes

- Reading every file in a folder when the contract names specific fixture files.
- Letting a collector decide how reports should be formatted.
- Treating missing or malformed JSON as "no findings."
- Reporting raw account IDs, hostnames, or customer names in public portfolio artifacts.
- Ignoring slow checks because they are not complete failures.

## 💡 Reminder

Collectors should gather facts. Decision functions should turn those facts into status.

## 🧼 Clean-Code Lens

- Keep resource and health records typed.
- Bound the number of resource records read.
- Make status rules visible in one function.
- Render reports from summaries, not from raw input files.
- Keep report language calm and actionable.

## 🧪 Practice Tasks

1. Add a `kind_counts` field to the summary.
2. Add a warning when a resource owner is `unknown`.
3. Treat checks above 2,000 ms as unhealthy instead of degraded.
4. Render slow checks in the Markdown report.
5. Add a test for the `max_resources` guard.

## ✅ Knowledge Check

1. Why should collectors be bounded?
2. Which function decides whether the service is healthy, degraded, or unhealthy?
3. Why are public resources treated as review-worthy?
4. What is the difference between a failed check and a slow check?
5. Why should reports use summaries instead of raw fixture records?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: bounded reads, summarize_status, public exposure, latency
  WATCH: raw resource identifiers may be inappropriate for public output
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Google Site Reliability Engineering: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)

## 🧭 Takeaways

- Good collectors are predictable and limited.
- Status rules should be obvious enough to review.
- Reports should help operators act without leaking sensitive details.

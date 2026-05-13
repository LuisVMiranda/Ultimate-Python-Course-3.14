# 06 - Service Health Dashboard Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local service health dashboard generator.
- Parse JSON Lines logs and health probe fixtures.
- Redact sensitive fields before writing dashboard artifacts.
- Test metric calculations, status classification, and report output.

## 🧠 Layman Explanation

This capstone builds a small operations report. It reads fake service logs and fake health-check probes, calculates useful numbers, decides whether the service is healthy, and writes a dashboard that a teammate could review.

The project does not need a live server, cloud account, or monitoring platform. That is intentional. Professional observability starts with trustworthy evidence and clear contracts before tool selection.

> Mental model: a dashboard is only as trustworthy as the evidence, rules, and redaction behind it.

## 🌍 Why This Matters

A service health dashboard is a realistic portfolio project for DevOps and cloud beginners. It shows that you can connect logs, metrics, health checks, testing, and operator handoff without pretending to run a production platform.

| Capstone Part | Professional Signal | Safety Rule |
|---|---|---|
| JSON Lines parser | Handles operational evidence | Report malformed lines |
| Metric summary | Understands service behavior | Include units and thresholds |
| Health probe evaluator | Knows routing signals | Separate degraded and failed checks |
| Redacted output | Protects private data | Mask sensitive fields |
| Markdown handoff | Communicates clearly | Keep status and reasons concise |
| Tests | Proves report behavior | Cover healthy and unhealthy paths |

## 📚 Concept Walkthrough

The capstone follows the whole month:

1. Read service logs from a local fixture file.
2. Parse valid JSON Lines records and track malformed lines.
3. Redact sensitive fields.
4. Calculate request count, error rate, and P95 latency.
5. Read health-check probe results.
6. Classify the service as healthy, degraded, unhealthy, or unknown.
7. Write `dashboard.json` and `dashboard.md`.
8. Test the behavior with local fixtures.

In a real system, this pattern could feed a web page, a chat notification, or a monitoring tool. The beginner version writes files so the logic remains visible.

## 💻 Code Example

This script builds and tests a local service health dashboard. It writes only inside `.verification-temp`.

```python
from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


SENSITIVE_KEYS = {"token", "password", "authorization", "api_key"}


@dataclass(frozen=True)
class LogEvent:
    level: str
    operation: str
    duration_ms: int
    fields: dict[str, object]


@dataclass(frozen=True)
class HealthProbe:
    name: str
    status: str
    message: str


@dataclass(frozen=True)
class Dashboard:
    service: str
    status: str
    request_count: int
    error_count: int
    error_rate: float
    p95_latency_ms: int
    malformed_log_lines: tuple[int, ...]
    probe_results: tuple[HealthProbe, ...]
    reasons: tuple[str, ...]


def reset_folder(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def redact_fields(fields: dict[str, object]) -> dict[str, object]:
    return {
        key: "***REDACTED***" if key.lower() in SENSITIVE_KEYS else value
        for key, value in fields.items()
    }


def parse_logs(path: Path) -> tuple[list[LogEvent], tuple[int, ...]]:
    events: list[LogEvent] = []
    malformed: list[int] = []
    with path.open("r", encoding="utf-8") as log_file:
        for line_number, line in enumerate(log_file, start=1):
            if not line.strip():
                continue
            try:
                payload = json.loads(line)
                events.append(
                    LogEvent(
                        level=str(payload["level"]).upper(),
                        operation=str(payload["operation"]),
                        duration_ms=int(payload["duration_ms"]),
                        fields=redact_fields(dict(payload.get("fields", {}))),
                    )
                )
            except (json.JSONDecodeError, KeyError, TypeError, ValueError):
                malformed.append(line_number)
    return events, tuple(malformed)


def load_probes(path: Path) -> tuple[HealthProbe, ...]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    probes = [
        HealthProbe(str(item["name"]), str(item["status"]), str(item.get("message", "")))
        for item in payload.get("checks", [])
    ]
    return tuple(sorted(probes, key=lambda probe: probe.name))


def nearest_rank(values: list[int], percentile: int) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    rank = max(1, round((percentile / 100) * len(ordered)))
    return ordered[rank - 1]


def classify_status(
    request_count: int,
    error_rate: float,
    p95_latency_ms: int,
    malformed_lines: tuple[int, ...],
    probes: tuple[HealthProbe, ...],
) -> tuple[str, tuple[str, ...]]:
    reasons: list[str] = []
    if request_count == 0:
        reasons.append("no request logs were available")
    if malformed_lines:
        reasons.append("some log lines could not be parsed")
    for probe in probes:
        if probe.status == "failed":
            reasons.append(f"{probe.name} probe failed")
        elif probe.status == "degraded":
            reasons.append(f"{probe.name} probe degraded")
        elif probe.status != "ok":
            reasons.append(f"{probe.name} probe has unknown status")
    if error_rate >= 0.10:
        reasons.append("error rate is at or above 10%")
    if p95_latency_ms >= 1000:
        reasons.append("p95 latency is at or above 1000 ms")
    if request_count == 0:
        return "unknown", tuple(reasons)
    if any("failed" in reason or "10%" in reason or "1000 ms" in reason for reason in reasons):
        return "unhealthy", tuple(reasons)
    if reasons:
        return "degraded", tuple(reasons)
    return "healthy", ()


def build_dashboard(service: str, log_path: Path, probe_path: Path) -> Dashboard:
    events, malformed = parse_logs(log_path)
    probes = load_probes(probe_path)
    request_count = len(events)
    error_count = sum(1 for event in events if event.level in {"ERROR", "CRITICAL"})
    error_rate = 0.0 if request_count == 0 else error_count / request_count
    p95_latency = nearest_rank([event.duration_ms for event in events], 95)
    status, reasons = classify_status(request_count, error_rate, p95_latency, malformed, probes)
    return Dashboard(service, status, request_count, error_count, error_rate, p95_latency, malformed, probes, reasons)


def write_dashboard(dashboard: Dashboard, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = asdict(dashboard)
    (output_dir / "dashboard.json").write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    reason_text = "\n".join(f"- {reason}" for reason in dashboard.reasons) or "- no issues detected"
    markdown = (
        f"# {dashboard.service} Health Dashboard\n\n"
        f"- status: {dashboard.status}\n"
        f"- requests: {dashboard.request_count}\n"
        f"- errors: {dashboard.error_count}\n"
        f"- error rate: {dashboard.error_rate:.1%}\n"
        f"- p95 latency: {dashboard.p95_latency_ms} ms\n\n"
        f"## Reasons\n\n{reason_text}\n"
    )
    (output_dir / "dashboard.md").write_text(markdown, encoding="utf-8")


class ServiceHealthDashboardTests(unittest.TestCase):
    def test_dashboard_reports_degraded_evidence(self) -> None:
        root = Path(".verification-temp") / "service-health-dashboard"
        reset_folder(root)
        logs = root / "logs.jsonl"
        probes = root / "probes.json"
        rows = [
            {"level": "INFO", "operation": "checkout", "duration_ms": 120, "fields": {"request_id": "r1"}},
            {"level": "WARNING", "operation": "checkout", "duration_ms": 650, "fields": {"token": "secret"}},
            "not json",
            {"level": "INFO", "operation": "inventory", "duration_ms": 220, "fields": {"request_id": "r3"}},
        ]
        with logs.open("w", encoding="utf-8") as log_file:
            for row in rows:
                log_file.write((row if isinstance(row, str) else json.dumps(row)) + "\n")
        probes.write_text(
            json.dumps({"checks": [{"name": "process", "status": "ok"}, {"name": "database", "status": "degraded"}]}),
            encoding="utf-8",
        )
        dashboard = build_dashboard("orders-api", logs, probes)
        write_dashboard(dashboard, root / "out")
        self.assertEqual(dashboard.status, "degraded")
        self.assertEqual(dashboard.request_count, 3)
        self.assertEqual(dashboard.malformed_log_lines, (3,))
        self.assertTrue((root / "out" / "dashboard.json").exists())
        self.assertIn("database probe degraded", (root / "out" / "dashboard.md").read_text(encoding="utf-8"))

    def test_failed_probe_makes_dashboard_unhealthy(self) -> None:
        root = Path(".verification-temp") / "service-health-dashboard-failed"
        reset_folder(root)
        logs = root / "logs.jsonl"
        probes = root / "probes.json"
        logs.write_text(
            json.dumps({"level": "INFO", "operation": "health", "duration_ms": 20, "fields": {}}) + "\n",
            encoding="utf-8",
        )
        probes.write_text(json.dumps({"checks": [{"name": "database", "status": "failed"}]}), encoding="utf-8")
        dashboard = build_dashboard("orders-api", logs, probes)
        self.assertEqual(dashboard.status, "unhealthy")


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Calling a dashboard healthy when there is no data.
- Hiding malformed evidence because it makes the report look cleaner.
- Writing private tokens or authorization headers into dashboard files.
- Letting one failed parser line crash the entire report.
- Mixing status rules inside output formatting code.

## 💡 Reminder

A dashboard is a decision aid. It should make the current status, reasons, and evidence limits easy to review.

## 🧼 Clean-Code Lens

- Keep parsing, metric calculation, classification, and output separate.
- Redact fields before they are stored in report objects.
- Use data classes to make report contracts visible.
- Sort probe results for stable output.
- Test degraded and unhealthy paths, not only the green path.

## 🧪 Practice Tasks

1. Add a `slow_request_count` field to the dashboard.
2. Add a required `config` probe and decide how missing probes should behave.
3. Write a test where error rate reaches 10%.
4. Add a short `operator_next_step` string to the Markdown report.
5. Explain how this local file-based project could later feed a web dashboard.

## ✅ Knowledge Check

1. Why does the capstone write both JSON and Markdown?
2. Which function decides whether the service is healthy, degraded, unhealthy, or unknown?
3. Why are malformed log lines included in the dashboard?
4. Where does redaction happen before report output?
5. Why does the project use local fixtures instead of a live monitoring platform?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: machine-readable JSON, human-readable Markdown
  WATCH: classify_status
  CONSIDER: evidence quality, parser limits, honest handoff
  WATCH: redact_fields inside parse_logs
  CONSIDER: testability, no credentials, visible logic first
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [OpenTelemetry logs documentation](https://opentelemetry.io/docs/concepts/signals/logs/)
- [Google Site Reliability Engineering: monitoring distributed systems](https://sre.google/sre-book/monitoring-distributed-systems/)

## 🧭 Takeaways

- The capstone turns logs, metrics, probes, redaction, and handoff into one coherent local tool.
- Dashboard status must be backed by explicit rules.
- Professional observability work values trustworthy evidence more than impressive-looking screens.

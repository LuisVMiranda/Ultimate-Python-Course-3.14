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

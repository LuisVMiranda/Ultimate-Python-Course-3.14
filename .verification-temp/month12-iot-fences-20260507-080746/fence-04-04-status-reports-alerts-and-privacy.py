from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class DeviceStatus:
    label: str
    state: str
    reason: str


@dataclass(frozen=True)
class AlertDecision:
    label: str
    severity: str
    reason: str


def sanitize_label(label: str) -> str:
    safe = []
    for char in label.lower():
        if char.isalnum() or char == "-":
            safe.append(char)
    cleaned = "".join(safe).strip("-")
    return cleaned[:32] or "device-demo"


def build_alerts(statuses: list[DeviceStatus]) -> list[AlertDecision]:
    alerts: list[AlertDecision] = []
    for status in statuses:
        if status.state == "warning":
            alerts.append(AlertDecision(sanitize_label(status.label), "review", status.reason))
        elif status.state == "stale":
            alerts.append(AlertDecision(sanitize_label(status.label), "urgent-review", status.reason))
    return alerts


def write_status_report(path: Path, statuses: list[DeviceStatus], rejected_count: int) -> None:
    counts: dict[str, int] = {}
    for status in statuses:
        counts[status.state] = counts.get(status.state, 0) + 1
    alerts = build_alerts(statuses)
    lines = [
        "# Simulated Connected Monitoring Report",
        "",
        "This local report uses fictional device labels and does not deliver real alerts.",
        "",
        "## Summary",
    ]
    for state in sorted(counts):
        lines.append(f"- {state}: {counts[state]}")
    lines.append(f"- rejected readings: {rejected_count}")
    lines.extend(["", "## Attention Needed"])
    if not alerts:
        lines.append("- none")
    for alert in alerts:
        lines.append(f"- {alert.label}: {alert.severity} - {alert.reason}")
    lines.extend(["", "## Production Gaps", "- add authenticated transport, secure alert delivery, audit logs, and operator workflow"])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    statuses = [
        DeviceStatus("greenhouse-a", "ok", "latest reading is recent and normal"),
        DeviceStatus("freezer-demo", "stale", "latest reading is 92.0s old"),
        DeviceStatus("pump-demo", "warning", "battery is below 20 percent"),
    ]
    report_path = Path("monitoring-report.example.md")
    write_status_report(report_path, statuses, rejected_count=2)
    print(report_path.read_text(encoding="utf-8"))
    report_path.unlink(missing_ok=True)

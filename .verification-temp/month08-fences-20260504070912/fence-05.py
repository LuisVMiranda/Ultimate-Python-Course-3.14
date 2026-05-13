from __future__ import annotations

from dataclasses import dataclass
from time import sleep
from typing import Callable


@dataclass(frozen=True)
class AlertItem:
    severity: str
    source: str
    title: str


def dedupe_key(alert: AlertItem) -> str:
    return f"{alert.severity}:{alert.source}:{alert.title}".lower()


def unique_alerts(alerts: list[AlertItem]) -> list[AlertItem]:
    seen: set[str] = set()
    unique: list[AlertItem] = []
    for alert in alerts:
        key = dedupe_key(alert)
        if key not in seen:
            seen.add(key)
            unique.append(alert)
    return unique


def build_batches(alerts: list[AlertItem]) -> dict[str, list[AlertItem]]:
    batches: dict[str, list[AlertItem]] = {}
    for alert in unique_alerts(alerts):
        batches.setdefault(alert.severity, []).append(alert)
    return batches


def send_batch_summaries(
    batches: dict[str, list[AlertItem]],
    send_summary: Callable[[str, list[AlertItem]], None],
    pace: Callable[[float], None] = sleep,
) -> int:
    sent = 0
    for severity in sorted(batches):
        send_summary(severity, batches[severity])
        sent += 1
        pace(0.2)
    return sent


if __name__ == "__main__":
    alerts = [
        AlertItem("warning", "backup", "Missing archive"),
        AlertItem("warning", "backup", "Missing archive"),
        AlertItem("critical", "billing", "Reconciliation failed"),
    ]
    delays: list[float] = []

    def preview_send(severity: str, items: list[AlertItem]) -> None:
        print(f"{severity}: {len(items)} unique alert(s)")

    total = send_batch_summaries(build_batches(alerts), preview_send, delays.append)
    print(f"sent summaries: {total}, planned delays: {delays}")

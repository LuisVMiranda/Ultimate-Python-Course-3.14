import json
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from pathlib import Path


class Status(StrEnum):
    ACCEPTED = "accepted"
    SUSPICIOUS = "suspicious"
    ANOMALOUS = "anomalous"
    REJECTED = "rejected"


@dataclass(frozen=True)
class ReadingDecision:
    status: Status
    reason: str


@dataclass
class PrivacySafeReport:
    device_label: str = "demo-device"
    location_label: str = "simulation-zone"
    counts: dict[str, int] = field(default_factory=lambda: {status.value: 0 for status in Status})
    reasons: list[str] = field(default_factory=list)
    privacy_note: str = "No real device IDs, exact locations, broker URLs, serial ports, IP addresses, or credentials are included."

    def add(self, decision: ReadingDecision) -> None:
        self.counts[decision.status.value] += 1
        if decision.reason not in self.reasons:
            self.reasons.append(decision.reason)


def classify_for_report(value: float, *, low: float, high: float, warning_high: float) -> ReadingDecision:
    if not low <= value <= high:
        return ReadingDecision(Status.REJECTED, "outside allowed range")
    if value >= warning_high:
        return ReadingDecision(Status.SUSPICIOUS, "near upper operating limit")
    return ReadingDecision(Status.ACCEPTED, "inside normal range")


def write_privacy_safe_report(report: PrivacySafeReport, path: Path) -> Path:
    if path.is_absolute():
        raise ValueError("use a relative report path in this local lesson")

    lower_path = str(path).lower()
    banned_fragments = ["password", "secret", "token", "mqtt://", "serial", "real-device", "home-address"]
    if any(fragment in lower_path for fragment in banned_fragments):
        raise ValueError("report path contains sensitive-looking text")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return path


def demo() -> None:
    report = PrivacySafeReport()
    for value in [21.0, 24.0, 78.0, 120.0]:
        report.add(classify_for_report(value, low=-40.0, high=85.0, warning_high=75.0))

    output = write_privacy_safe_report(report, Path(".verification-temp/iot-month09-report/report.json"))
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    demo()

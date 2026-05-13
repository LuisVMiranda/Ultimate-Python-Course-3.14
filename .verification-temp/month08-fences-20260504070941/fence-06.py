from __future__ import annotations

import json
import unittest
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path
from time import sleep
from typing import Callable, Protocol


ALLOWED_SEVERITIES = {"info", "warning", "critical"}


@dataclass(frozen=True)
class Alert:
    title: str
    severity: str
    recipients: tuple[str, ...]
    summary: str
    evidence_id: str


@dataclass(frozen=True)
class DeliveryAttempt:
    title: str
    severity: str
    recipient_count: int
    status: str
    refused_count: int
    error: str = ""


class EmailTransport(Protocol):
    def send_message(self, message: EmailMessage) -> dict[str, str]:
        """Return refused recipients mapped to a reason."""


class FakeEmailTransport:
    def __init__(self, refused: set[str] | None = None) -> None:
        self.refused = refused or set()
        self.messages: list[EmailMessage] = []

    def send_message(self, message: EmailMessage) -> dict[str, str]:
        self.messages.append(message)
        recipients = parse_recipients(str(message["To"]))
        return {
            recipient: "simulated refusal"
            for recipient in recipients
            if recipient in self.refused
        }


def parse_recipients(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def looks_like_email(address: str) -> bool:
    local, separator, domain = address.partition("@")
    return bool(local and separator and "." in domain and " " not in address)


def reject_header_breaks(value: str, field_name: str) -> None:
    if "\n" in value or "\r" in value:
        raise ValueError(f"{field_name} cannot contain line breaks")


def validate_alert(alert: Alert) -> list[str]:
    errors: list[str] = []
    if alert.severity not in ALLOWED_SEVERITIES:
        errors.append("unsupported severity")
    if not alert.title.strip():
        errors.append("title is required")
    if len(alert.title) > 90:
        errors.append("title is too long")
    if not alert.recipients:
        errors.append("recipient is required")
    for recipient in alert.recipients:
        if not looks_like_email(recipient):
            errors.append(f"invalid recipient: {recipient}")
    if not alert.summary.strip():
        errors.append("summary is required")
    if not alert.evidence_id.strip():
        errors.append("evidence id is required")
    return errors


def build_message(sender: str, alert: Alert) -> EmailMessage:
    reject_header_breaks(sender, "sender")
    reject_header_breaks(alert.title, "title")
    for recipient in alert.recipients:
        reject_header_breaks(recipient, "recipient")

    message = EmailMessage()
    message["From"] = sender
    message["To"] = ", ".join(alert.recipients)
    message["Subject"] = f"[{alert.severity}] {alert.title}"
    message.set_content(
        f"{alert.summary}\n\n"
        f"Evidence ID: {alert.evidence_id}\n"
        "Review the source report before forwarding this alert.\n"
    )
    return message


def send_alerts(
    sender: str,
    alerts: list[Alert],
    transport: EmailTransport,
    pace: Callable[[float], None] = sleep,
) -> list[DeliveryAttempt]:
    attempts: list[DeliveryAttempt] = []
    for alert in alerts:
        errors = validate_alert(alert)
        if errors:
            attempts.append(
                DeliveryAttempt(
                    title=alert.title or "<missing>",
                    severity=alert.severity,
                    recipient_count=len(alert.recipients),
                    status="invalid",
                    refused_count=0,
                    error="; ".join(errors),
                )
            )
            continue

        try:
            message = build_message(sender, alert)
            refused = transport.send_message(message)
        except (OSError, TimeoutError, ValueError) as exc:
            attempts.append(
                DeliveryAttempt(
                    title=alert.title,
                    severity=alert.severity,
                    recipient_count=len(alert.recipients),
                    status="failed",
                    refused_count=0,
                    error=type(exc).__name__,
                )
            )
            continue

        status = "sent" if not refused else "partial"
        if len(refused) == len(alert.recipients):
            status = "failed"
        attempts.append(
            DeliveryAttempt(
                title=alert.title,
                severity=alert.severity,
                recipient_count=len(alert.recipients),
                status=status,
                refused_count=len(refused),
            )
        )
        pace(0.1)
    return attempts


def redact_attempt(attempt: DeliveryAttempt) -> dict[str, object]:
    return {
        "title": attempt.title[:90],
        "severity": attempt.severity,
        "recipient_count": attempt.recipient_count,
        "status": attempt.status,
        "refused_count": attempt.refused_count,
        "error_type": attempt.error,
    }


def write_delivery_report(attempts: list[DeliveryAttempt], path: Path) -> Path:
    report = {
        "attempt_count": len(attempts),
        "sent_count": sum(1 for attempt in attempts if attempt.status == "sent"),
        "failed_count": sum(1 for attempt in attempts if attempt.status == "failed"),
        "attempts": [redact_attempt(attempt) for attempt in attempts],
    }
    path.write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")
    return path


class AlertSenderTests(unittest.TestCase):
    def test_sends_valid_alerts_and_reports_partial_refusal(self) -> None:
        transport = FakeEmailTransport(refused={"old-list@example.com"})
        delays: list[float] = []
        alerts = [
            Alert(
                title="Backup review needed",
                severity="warning",
                recipients=("ops@example.com", "old-list@example.com"),
                summary="One expected archive was not found.",
                evidence_id="backup-2026-05-04",
            )
        ]

        attempts = send_alerts(
            "automation@example.com",
            alerts,
            transport,
            delays.append,
        )

        self.assertEqual(attempts[0].status, "partial")
        self.assertEqual(attempts[0].refused_count, 1)
        self.assertEqual(len(transport.messages), 1)
        self.assertEqual(delays, [0.1])

    def test_invalid_alert_does_not_send(self) -> None:
        transport = FakeEmailTransport()
        attempts = send_alerts(
            "automation@example.com",
            [
                Alert(
                    title="",
                    severity="urgent",
                    recipients=("bad recipient",),
                    summary="Needs review.",
                    evidence_id="case-1",
                )
            ],
            transport,
            lambda _seconds: None,
        )

        self.assertEqual(attempts[0].status, "invalid")
        self.assertEqual(len(transport.messages), 0)

    def test_report_records_metadata_without_message_body(self) -> None:
        attempts = [
            DeliveryAttempt(
                title="Private customer review",
                severity="info",
                recipient_count=1,
                status="sent",
                refused_count=0,
            )
        ]
        output = Path("generated-alert-output") / "capstone-tests"
        output.mkdir(parents=True, exist_ok=True)
        report_path = write_delivery_report(
            attempts,
            output / "delivery-report.json",
        )
        data = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(data["attempt_count"], 1)
        self.assertEqual(data["sent_count"], 1)
        self.assertNotIn("body", data["attempts"][0])


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

from dataclasses import dataclass
from email.message import EmailMessage
from typing import Protocol


class MailTransport(Protocol):
    def send_message(self, message: EmailMessage) -> dict[str, str]:
        """Return refused recipients mapped to a reason."""


@dataclass(frozen=True)
class DeliveryReport:
    subject: str
    recipient_count: int
    accepted_count: int
    refused_count: int
    status: str


class FakeMailTransport:
    def __init__(self, refused: set[str] | None = None) -> None:
        self.refused = refused or set()
        self.sent_subjects: list[str] = []

    def send_message(self, message: EmailMessage) -> dict[str, str]:
        self.sent_subjects.append(str(message["Subject"]))
        recipients = [item.strip() for item in str(message["To"]).split(",")]
        return {
            recipient: "simulated refusal"
            for recipient in recipients
            if recipient in self.refused
        }


def deliver_with_report(
    transport: MailTransport,
    message: EmailMessage,
) -> DeliveryReport:
    recipients = [item.strip() for item in str(message["To"]).split(",") if item.strip()]
    refused = transport.send_message(message)
    accepted_count = len(recipients) - len(refused)
    status = "sent" if not refused else "partial"
    if accepted_count == 0:
        status = "failed"
    return DeliveryReport(
        subject=str(message["Subject"]),
        recipient_count=len(recipients),
        accepted_count=accepted_count,
        refused_count=len(refused),
        status=status,
    )


if __name__ == "__main__":
    message = EmailMessage()
    message["From"] = "automation@example.com"
    message["To"] = "ops@example.com, old-list@example.com"
    message["Subject"] = "[info] Daily report ready"
    message.set_content("The daily automation report is ready for review.")

    report = deliver_with_report(
        FakeMailTransport(refused={"old-list@example.com"}),
        message,
    )
    print(report)

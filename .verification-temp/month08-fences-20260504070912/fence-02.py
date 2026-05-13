from __future__ import annotations

from dataclasses import dataclass
from email.message import EmailMessage


@dataclass(frozen=True)
class AlertEmail:
    sender: str
    recipients: tuple[str, ...]
    subject: str
    headline: str
    details: tuple[str, ...]


def reject_header_breaks(value: str, field_name: str) -> None:
    if "\n" in value or "\r" in value:
        raise ValueError(f"{field_name} cannot contain line breaks")


def build_plain_text_body(alert: AlertEmail) -> str:
    detail_lines = "\n".join(f"- {item}" for item in alert.details)
    return (
        f"{alert.headline}\n\n"
        "What happened:\n"
        f"{detail_lines}\n\n"
        "Next step: review the automation report before taking action.\n"
    )


def build_alert_message(alert: AlertEmail) -> EmailMessage:
    reject_header_breaks(alert.sender, "sender")
    reject_header_breaks(alert.subject, "subject")
    for recipient in alert.recipients:
        reject_header_breaks(recipient, "recipient")

    message = EmailMessage()
    message["From"] = alert.sender
    message["To"] = ", ".join(alert.recipients)
    message["Subject"] = alert.subject
    message.set_content(build_plain_text_body(alert))
    return message


if __name__ == "__main__":
    alert = AlertEmail(
        sender="automation@example.com",
        recipients=("ops@example.com", "lead@example.com"),
        subject="[warning] Backup review needed",
        headline="Backup review found missing files.",
        details=("Missing: invoices-archive.zip", "Report: generated locally"),
    )
    print(build_alert_message(alert).as_string())

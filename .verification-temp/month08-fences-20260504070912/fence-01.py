from __future__ import annotations

from dataclasses import dataclass


ALLOWED_SEVERITIES = {"info", "warning", "critical"}


@dataclass(frozen=True)
class Alert:
    title: str
    severity: str
    recipients: tuple[str, ...]
    summary: str


def looks_like_email(address: str) -> bool:
    local, separator, domain = address.strip().partition("@")
    return bool(local and separator and "." in domain and " " not in address)


def validate_alert(alert: Alert) -> list[str]:
    errors: list[str] = []
    if alert.severity not in ALLOWED_SEVERITIES:
        errors.append(f"unsupported severity: {alert.severity}")
    if not alert.title.strip():
        errors.append("title is required")
    if not alert.recipients:
        errors.append("at least one recipient is required")
    for recipient in alert.recipients:
        if not looks_like_email(recipient):
            errors.append(f"invalid recipient: {recipient}")
    if len(alert.summary) > 500:
        errors.append("summary is too long for an alert preview")
    return errors


def build_alert_preview(alert: Alert) -> str:
    errors = validate_alert(alert)
    if errors:
        return "NOT READY\n" + "\n".join(f"- {error}" for error in errors)

    recipients = ", ".join(alert.recipients)
    return (
        f"[{alert.severity.upper()}] {alert.title}\n"
        f"To: {recipients}\n"
        f"Summary: {alert.summary}"
    )


if __name__ == "__main__":
    alert = Alert(
        title="Daily backup check needs review",
        severity="warning",
        recipients=("ops@example.com",),
        summary="Two expected backup files were not found in the review folder.",
    )
    print(build_alert_preview(alert))

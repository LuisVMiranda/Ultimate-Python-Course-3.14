# SMTP Transports, Credentials, And Delivery Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what SMTP does in an email workflow.
- Keep credentials outside lesson code and delivery logs.
- Use a transport interface so tests can avoid live email.
- Record delivery attempts without storing full message bodies.
- Identify common SMTP failure categories.

## 🧠 Layman Explanation

If `EmailMessage` is the letter, SMTP is the mail counter that accepts it for delivery. The counter may be closed, reject the sender, reject some recipients, or require proof that you are allowed to send.

> Key mental model: message construction asks "what should be sent"; SMTP asks "can this be delivered through this server right now?"

## 🌍 Why This Matters

Production scripts should not send email directly from random code paths. They need configuration, timeouts, TLS, authentication, error handling, delivery records, and tests that do not contact a live server.

Beginner examples should avoid real SMTP credentials. A fake transport teaches the structure while preventing accidental sends.

## 📚 Concept Walkthrough

| Boundary | Role | Professional Concern |
|---|---|---|
| SMTP host and port | Mail server endpoint | Comes from trusted config. |
| TLS | Encrypts the connection | Required before credentials on normal SMTP. |
| Login | Authenticates sender | Never hard-code or log passwords. |
| `send_message` | Hands message to server | May partially fail. |
| Delivery report | Records attempt outcome | Keep metadata, not private body text. |

## 💻 Code Example

This example uses a fake transport with the same shape as a sender. It records metadata only.

```python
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
```

## ⚠️ Common Mistakes

- Hard-coding SMTP passwords in source files.
- Printing SMTP debug output in a shared terminal when messages contain private data.
- Treating "accepted by SMTP" as proof that a person read the email.
- Ignoring partial recipient refusal.
- Making tests depend on an internet connection.

## 💡 Reminder

A delivery report should prove what the script attempted without becoming a second copy of the private message.

## 🧼 Clean-Code Lens

- Hide live SMTP details behind a small transport boundary.
- Inject the transport into delivery functions.
- Store counts, statuses, and safe subjects in reports.
- Keep credentials in environment or secret-management systems outside tutorial examples.
- Test partial failure paths with fake transports.

## 🧪 Practice Tasks

1. Add a `transport_name` field to `DeliveryReport`.
2. Add a fake transport that raises `TimeoutError`.
3. Add logic that marks a timeout as `retry_later`.
4. Add a redacted report dictionary for JSON output.
5. Write a test for all-recipient refusal.

## ✅ Knowledge Check

1. What role does SMTP play after an email message is built?
2. Why should live credentials stay outside beginner examples?
3. Why does the example use a `MailTransport` protocol?
4. What does partial refusal mean?
5. Why is a delivery report different from a message archive?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: server handoff, connection, authentication, delivery attempt
END

CHECK 2
BEGIN
  CONSIDER: accidental commits, logs, shared screenshots, account abuse
END

CHECK 3
BEGIN
  CONSIDER: test fake, dependency injection, no live network
END

CHECK 4
BEGIN
  CONSIDER: some recipients accepted, some refused, review status
END

CHECK 5
BEGIN
  CONSIDER: metadata only, privacy, evidence without full body
END
```

## 🔗 Resources

- [Official Python 3.14 smtplib documentation](https://docs.python.org/3.14/library/smtplib.html)
- [Official Python 3.14 ssl documentation](https://docs.python.org/3.14/library/ssl.html)
- [Official Python 3.14 typing documentation](https://docs.python.org/3.14/library/typing.html)
- [Official Python 3.14 email.message documentation](https://docs.python.org/3.14/library/email.message.html)

## 🧭 Takeaways

- SMTP is a transport boundary, not the place to design alert content.
- Fake transports make delivery behavior testable and safe.
- Delivery evidence should be useful without exposing secrets or full private bodies.


# Building Email Messages With EmailMessage

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between email headers and email body content.
- Build a plain-text email with `email.message.EmailMessage`.
- Validate alert fields before turning them into an email.
- Avoid header injection and subject-line privacy mistakes.
- Serialize a message for review without sending it.

## 🧠 Layman Explanation

An email message is like a labeled envelope plus a note inside. The headers are the envelope labels: who it is from, who it goes to, and what the subject says. The body is the note. A good script keeps both parts clear and avoids letting untrusted text write its own labels.

> Key mental model: build the message object first; delivery is a separate decision.

## 🌍 Why This Matters

Python's `email` package helps create standards-aware email objects. That is different from SMTP delivery. This separation is useful in professional automation because you can test and inspect messages before any network connection exists.

For beginner automation, plain-text messages are usually the safest starting point. HTML email, tracking pixels, calendar invites, and rich templates add complexity and privacy risk. Learn the message boundary first.

## 📚 Concept Walkthrough

| Email Part | What It Contains | Safety Concern |
|---|---|---|
| `From` | Sender address | Should come from config, not user input. |
| `To` | Recipient addresses | Must be validated and intentionally chosen. |
| `Subject` | Short mailbox preview | Avoid secrets and newline characters. |
| Body | Main alert details | Keep private data minimal and actionable. |
| Serialized message | Text or bytes representation | Review carefully before logging. |

## 💻 Code Example

This example builds an `EmailMessage` for review. It does not send email.

```python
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
```

## ⚠️ Common Mistakes

- Building email by concatenating raw header strings.
- Allowing newline characters in subject or address fields.
- Logging the full serialized message when it contains private data.
- Putting too much information into the subject.
- Mixing message-building code with SMTP login code.

## 💡 Reminder

Treat headers as structured fields, not as a place to paste untrusted text.

## 🧼 Clean-Code Lens

- Use `EmailMessage` instead of raw MIME strings.
- Keep body-building in its own function.
- Validate fields before setting headers.
- Keep the subject short and non-sensitive.
- Return a message object that tests can inspect.

## 🧪 Practice Tasks

1. Add a `reply_to` field and validate it before setting a header.
2. Add a maximum subject length rule.
3. Add a body section called `Evidence to review`.
4. Write a function that returns only safe metadata for logs.
5. Add a test that rejects a subject containing `\nBcc:`.

## ✅ Knowledge Check

1. What is the difference between an email header and the email body?
2. Why does the example reject newline characters in header fields?
3. Why is `EmailMessage` safer than hand-building a raw email string?
4. Why should delivery logic stay separate from message construction?
5. What parts of a serialized message might be unsafe to log?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: envelope-like metadata, main content, mailbox display
END

CHECK 2
BEGIN
  CONSIDER: header injection, unintended fields, Bcc abuse
END

CHECK 3
BEGIN
  CONSIDER: structured API, RFC behavior, fewer formatting mistakes
END

CHECK 4
BEGIN
  CONSIDER: testability, no network, fake transport, review first
END

CHECK 5
BEGIN
  CONSIDER: recipients, subject, body details, internal paths
END
```

## 🔗 Resources

- [Official Python 3.14 EmailMessage documentation](https://docs.python.org/3.14/library/email.message.html)
- [Official Python 3.14 email package documentation](https://docs.python.org/3.14/library/email.html)
- [Official Python 3.14 email examples](https://docs.python.org/3.14/library/email.examples.html)

## 🧭 Takeaways

- `EmailMessage` lets you build and inspect messages before sending.
- Header fields need stricter validation than normal body text.
- Plain-text alert emails are a strong first professional pattern.


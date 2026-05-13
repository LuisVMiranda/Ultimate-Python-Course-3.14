# Building Email Notifications Safely

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build an email-shaped notification with `EmailMessage`.
- Separate notification rendering from delivery.
- Write messages to a safe local outbox during learning and tests.
- Identify secrets, private content, and header-injection risks.
- Explain why real email sending needs provider and compliance controls.

## 🧠 Layman Explanation

An email notification has two parts: the message you write and the delivery system that sends it. Mixing those parts makes testing hard and mistakes dangerous. For learning, write messages to a local outbox first, like placing letters in a tray before a mail carrier takes them.

> Key mental model: render the message in one place, deliver it through a separate boundary.

That boundary lets tests inspect the message without contacting a real SMTP server.

## 🌍 Why This Matters

Web applications send password reset links, order receipts, report summaries, alerts, invitations, and support updates. Email mistakes can leak private data, expose tokens, spam users, or break legal requirements. Developers need to know the shape of email work before trusting a framework or provider SDK.

This lesson avoids real SMTP credentials. It teaches safe composition and local delivery boundaries first.

## 📚 Concept Walkthrough

| Part | Meaning | Safety Concern |
|---|---|---|
| Header | Metadata such as `From`, `To`, and `Subject` | Do not allow newline injection. |
| Body | Human-readable message content | Avoid unnecessary private data. |
| Renderer | Function that creates the message | Keep deterministic and testable. |
| Delivery adapter | Function that sends or stores the message | Hide credentials and network behavior. |
| Outbox | Local folder of generated messages | Useful for tests and demos. |

## 💻 Code Example

This example builds a report-ready notification and writes it to a local outbox file. It does not send real mail.

```python
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path
import re


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@dataclass(frozen=True)
class ReportNotification:
    recipient: str
    report_name: str
    report_url: str


def validate_header_value(value: str) -> str:
    cleaned = value.strip()
    if "\n" in cleaned or "\r" in cleaned:
        raise ValueError("Header values must not contain newlines.")
    return cleaned


def build_report_message(notification: ReportNotification) -> EmailMessage:
    recipient = validate_header_value(notification.recipient.lower())
    report_name = validate_header_value(notification.report_name)
    if EMAIL_RE.fullmatch(recipient) is None:
        raise ValueError("Recipient email is invalid.")
    if not notification.report_url.startswith("https://"):
        raise ValueError("Report URLs must use HTTPS.")

    message = EmailMessage()
    message["From"] = "reports@example.com"
    message["To"] = recipient
    message["Subject"] = f"Your report is ready: {report_name}"
    message.set_content(
        "\n".join(
            [
                "Hello,",
                "",
                f"Your report '{report_name}' is ready.",
                f"Open it here: {notification.report_url}",
                "",
                "If you did not request this report, contact support.",
            ]
        )
    )
    return message


def write_to_outbox(message: EmailMessage, outbox_dir: Path, message_id: str) -> Path:
    safe_id = validate_header_value(message_id)
    if not safe_id.replace("-", "").isalnum():
        raise ValueError("Message ID must be simple.")

    outbox_dir.mkdir(parents=True, exist_ok=True)
    destination = outbox_dir / f"{safe_id}.eml"
    destination.write_text(message.as_string(), encoding="utf-8")
    return destination
```

The renderer validates header-like values because attackers can try to inject extra headers with newline characters.

## ⚠️ Common Mistakes

- Sending real email from tests.
- Logging SMTP usernames, passwords, reset tokens, or private report bodies.
- Letting user input create arbitrary email headers.
- Putting full sensitive reports directly in email bodies.
- Treating a successful local write as proof that a real email provider accepted delivery.

## 💡 Reminder

Email is a delivery channel, not a private database. Put only the minimum useful information in the message.

## 🧼 Clean-Code Lens

- Keep message rendering pure and easy to test.
- Put SMTP or provider calls behind a delivery adapter.
- Validate header values before assigning them.
- Prefer secure links over large private email bodies.
- Use environment variables or secret managers for real credentials, never source files.

## 🧪 Practice Tasks

1. Add a plain text footer that includes a support address.
2. Add a `build_failure_message()` function for failed report generation.
3. Write a fake delivery adapter that stores messages in a list for tests.
4. Add validation that rejects subjects longer than 120 characters.
5. Explain what would change before using `smtplib.SMTP_SSL` in production.

## ✅ Knowledge Check

1. Why should rendering and delivery be separate?
2. What is header injection?
3. Why does the example write to an outbox instead of sending real mail?
4. Which values should never appear in logs?
5. Why should a report email usually link to a report instead of embedding all data?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: footer, failure notification, fake adapter, subject length, SMTP_SSL setup
  WATCH: credentials in code, live email tests, newline headers
END

KNOWLEDGE CHECK
BEGIN
  USE: renderer, adapter, header newline, outbox, secrets, minimal private content
END
```

## 🔗 Resources

- [Official Python `email.message.EmailMessage` documentation](https://docs.python.org/3.14/library/email.message.html)
- [Official Python `smtplib` documentation](https://docs.python.org/3.14/library/smtplib.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Forgot Password Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html)

## 🧭 Takeaways

- Email code has rendering and delivery boundaries.
- Local outboxes make notification behavior testable and safe.
- Header values need validation before user input reaches them.
- Real email sending adds credential, privacy, compliance, and monitoring concerns.

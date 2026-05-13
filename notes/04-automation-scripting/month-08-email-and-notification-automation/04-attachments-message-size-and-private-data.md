# Attachments, Message Size, And Private Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why attachments increase notification risk.
- Validate attachment paths before adding them to a message.
- Detect basic MIME types for files.
- Limit attachment size in beginner automation.
- Avoid leaking private local paths in email content.

## 🧠 Layman Explanation

An attachment is like handing someone a folder with the note. The note may be short, but the folder can contain private details, oversized files, or evidence that should stay inside the team.

> Key mental model: attach less, summarize more, and make the reviewer choose when full evidence should move.

## 🌍 Why This Matters

Email attachments are convenient, but they are also copied, forwarded, archived, scanned, and downloaded. An automation script that attaches files without checks can expose customer data, internal paths, reports with secrets, or stale evidence.

Professional automation often sends a short alert with a link to a controlled system instead of attaching everything. When a beginner project does use attachments, it should keep them small, explicit, and generated for training.

## 📚 Concept Walkthrough

| Attachment Concern | Risk | Safer Habit |
|---|---|---|
| File path | Reveals local machine or user names | Mention file name only in email. |
| File size | Bounces or slows delivery | Set a small limit and fail clearly. |
| File type | Misleading or unsafe content | Detect and allow only expected types. |
| Private data | Gets forwarded outside the team | Redact or summarize before attaching. |
| Missing file | Sends incomplete evidence | Validate before building message. |

## 💻 Code Example

This example attaches one generated text report after validating the path and size. It uses the Python 3.14 `mimetypes.guess_file_type` API for file paths.

```python
from __future__ import annotations

from email.message import EmailMessage
from mimetypes import guess_file_type
from pathlib import Path


MAX_ATTACHMENT_BYTES = 100_000
ALLOWED_MIME_TYPES = {"text/plain", "application/json"}


def validate_attachment(path: Path) -> None:
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"attachment not found: {path.name}")
    if path.stat().st_size > MAX_ATTACHMENT_BYTES:
        raise ValueError(f"attachment too large: {path.name}")

    mime_type, _encoding = guess_file_type(path)
    if mime_type not in ALLOWED_MIME_TYPES:
        raise ValueError(f"unsupported attachment type: {mime_type or 'unknown'}")


def add_text_attachment(message: EmailMessage, path: Path) -> None:
    validate_attachment(path)
    content = path.read_text(encoding="utf-8")
    message.add_attachment(
        content,
        subtype="plain",
        filename=path.name,
    )


def build_message_with_report(report_path: Path) -> EmailMessage:
    message = EmailMessage()
    message["From"] = "automation@example.com"
    message["To"] = "ops@example.com"
    message["Subject"] = "[info] Review generated report"
    message.set_content(
        "A generated report is attached. Review it before external sharing."
    )
    add_text_attachment(message, report_path)
    return message


if __name__ == "__main__":
    output = Path("generated-alert-output")
    output.mkdir(parents=True, exist_ok=True)
    report = output / "alert-report.txt"
    report.write_text("status: review needed\n", encoding="utf-8")
    message = build_message_with_report(report)
    print(message.get_content_type())
    print(message.is_multipart())
```

## ⚠️ Common Mistakes

- Attaching source files instead of generated review files.
- Mentioning full local paths in the email body.
- Allowing any file extension because it exists.
- Ignoring attachment size until the mail server rejects it.
- Treating a MIME type guess as a security guarantee.

## 💡 Reminder

An attachment should be intentional evidence, not a shortcut around writing a clear alert.

## 🧼 Clean-Code Lens

- Put attachment validation in its own function.
- Keep size limits obvious and configurable.
- Use file names in messages, not absolute paths.
- Prefer generated reports over raw private files.
- Test missing, oversized, and unsupported attachments.

## 🧪 Practice Tasks

1. Add JSON attachment support using `add_attachment` with the right subtype.
2. Add a rule that refuses hidden files.
3. Add a report entry that records attachment name and byte size only.
4. Add a test for a missing attachment.
5. Write a short policy for when alerts should link to evidence instead of attaching it.

## ✅ Knowledge Check

1. Why do attachments create more privacy risk than plain alert text?
2. Why should the email body avoid full local paths?
3. What does a MIME type guess help with, and what does it not prove?
4. Why should beginner automation use a small attachment size limit?
5. Why are generated reports safer than raw source files?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: copied file, forwarding, archive, downloaded evidence
END

CHECK 2
BEGIN
  CONSIDER: machine names, usernames, internal folder layout
END

CHECK 3
BEGIN
  CONSIDER: expected handling, not full content security, allowlist
END

CHECK 4
BEGIN
  CONSIDER: bounce risk, performance, predictable delivery
END

CHECK 5
BEGIN
  CONSIDER: minimized data, reviewable format, controlled content
END
```

## 🔗 Resources

- [Official Python 3.14 mimetypes documentation](https://docs.python.org/3.14/library/mimetypes.html)
- [Official Python 3.14 email.message documentation](https://docs.python.org/3.14/library/email.message.html)
- [Official Python 3.14 pathlib documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Attachments need path, type, size, and privacy checks.
- Email bodies should describe evidence without exposing full local paths.
- A summary alert is often safer than a file-heavy alert.

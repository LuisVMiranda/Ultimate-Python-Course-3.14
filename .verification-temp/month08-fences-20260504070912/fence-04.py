from __future__ import annotations

from email.message import EmailMessage
from mimetypes import guess_file_type
from pathlib import Path
from tempfile import TemporaryDirectory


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
    with TemporaryDirectory() as folder:
        report = Path(folder) / "alert-report.txt"
        report.write_text("status: review needed\n", encoding="utf-8")
        message = build_message_with_report(report)
        print(message.get_content_type())
        print(message.is_multipart())

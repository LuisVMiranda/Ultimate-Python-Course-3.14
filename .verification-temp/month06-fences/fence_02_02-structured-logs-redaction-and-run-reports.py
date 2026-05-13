import io
import json
import logging
import re


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w.-]+")


def redact_text(value: str) -> str:
    return EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)


class JsonLineFormatter(logging.Formatter):
    allowed_fields = {"job", "status", "review_count", "output_name"}

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": redact_text(record.getMessage()),
        }
        for field in self.allowed_fields:
            if hasattr(record, field):
                raw_value = getattr(record, field)
                payload[field] = redact_text(str(raw_value))
        return json.dumps(payload, sort_keys=True)


def build_logger(stream: io.StringIO) -> logging.Logger:
    logger = logging.getLogger("backup_check.lesson02")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonLineFormatter())
    logger.addHandler(handler)
    logger.propagate = False
    return logger


stream = io.StringIO()
logger = build_logger(stream)
logger.warning(
    "review needed for owner alice@example.test",
    extra={
        "job": "backup-check",
        "status": "review",
        "review_count": 3,
        "output_name": "2026-05-04-backup-report.md",
    },
)

line = stream.getvalue().strip()
print(json.loads(line)["message"])
print(json.loads(line)["review_count"])
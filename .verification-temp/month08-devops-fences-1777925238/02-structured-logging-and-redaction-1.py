from io import StringIO
import json
import logging
import unittest


SENSITIVE_KEYS = {"password", "token", "api_key", "authorization", "secret"}


def redact_value(key: str, value: object) -> object:
    if key.lower() in SENSITIVE_KEYS:
        return "***REDACTED***"
    return value


def build_log_event(
    service: str,
    operation: str,
    level: str,
    message: str,
    fields: dict[str, object],
) -> dict[str, object]:
    clean_fields = {key: redact_value(key, value) for key, value in fields.items()}
    return {
        "service": service,
        "operation": operation,
        "level": level,
        "message": message,
        "fields": clean_fields,
    }


def configure_stream_logger(stream: StringIO) -> logging.Logger:
    logger = logging.getLogger("course.devops.structured")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_event(logger: logging.Logger, event: dict[str, object]) -> None:
    level_name = str(event["level"]).upper()
    level = logging.getLevelNamesMapping().get(level_name, logging.INFO)
    logger.log(level, json.dumps(event, sort_keys=True))


class StructuredLoggingTests(unittest.TestCase):
    def test_log_event_is_json_and_redacted(self) -> None:
        stream = StringIO()
        logger = configure_stream_logger(stream)
        event = build_log_event(
            service="billing-worker",
            operation="send_invoice",
            level="INFO",
            message="invoice queued",
            fields={"request_id": "req-778", "api_key": "private-key"},
        )
        log_event(logger, event)
        written = json.loads(stream.getvalue())
        self.assertEqual(written["fields"]["api_key"], "***REDACTED***")
        self.assertEqual(written["fields"]["request_id"], "req-778")

    def test_unknown_level_falls_back_to_info(self) -> None:
        stream = StringIO()
        logger = configure_stream_logger(stream)
        event = build_log_event("orders-api", "create", "NOTICE", "queued", {})
        log_event(logger, event)
        self.assertIn('"level": "NOTICE"', stream.getvalue())


if __name__ == "__main__":
    unittest.main()

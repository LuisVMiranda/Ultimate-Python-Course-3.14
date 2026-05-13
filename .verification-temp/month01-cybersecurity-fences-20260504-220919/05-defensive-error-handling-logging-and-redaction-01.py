import re
import unittest


SECRET_PATTERNS = [
    re.compile(r"(?i)(token=)[A-Za-z0-9._-]+"),
    re.compile(r"(?i)(password=)[^&\s]+"),
    re.compile(r"(?i)(authorization:\s*bearer\s+)[A-Za-z0-9._-]+"),
]


def redact_message(message: str) -> str:
    redacted = message
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: match.group(1) + "[REDACTED]", redacted)
    return redacted


def safe_error_summary(operation: str, error: Exception) -> dict[str, str]:
    return {
        "operation": operation,
        "status": "failed",
        "safe_message": "The operation failed validation or processing.",
        "debug_hint": redact_message(type(error).__name__),
    }


def parse_positive_limit(raw_value: str) -> int:
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError("Limit must be a whole number.") from exc

    if not 1 <= value <= 100:
        raise ValueError("Limit must be between 1 and 100.")
    return value


class RedactionTests(unittest.TestCase):
    def test_redacts_token_and_password(self) -> None:
        message = "token=abc123 password=hunter2"
        self.assertEqual(redact_message(message), "token=[REDACTED] password=[REDACTED]")

    def test_redacts_bearer_token(self) -> None:
        message = "Authorization: Bearer abc.def.ghi"
        self.assertIn("[REDACTED]", redact_message(message))

    def test_limit_validation(self) -> None:
        self.assertEqual(parse_positive_limit("25"), 25)
        with self.assertRaises(ValueError):
            parse_positive_limit("1000")


if __name__ == "__main__":
    unittest.main()

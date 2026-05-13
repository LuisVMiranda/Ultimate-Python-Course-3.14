from dataclasses import dataclass, asdict
import json
import unittest


SENSITIVE_KEYS = {"password", "token", "api_key", "authorization"}


@dataclass(frozen=True)
class ServiceEvent:
    timestamp: str
    level: str
    service: str
    operation: str
    status: str
    duration_ms: int
    fields: dict[str, str]


def redact_fields(fields: dict[str, str]) -> dict[str, str]:
    redacted: dict[str, str] = {}
    for key, value in fields.items():
        if key.lower() in SENSITIVE_KEYS:
            redacted[key] = "***REDACTED***"
        else:
            redacted[key] = value
    return redacted


def event_to_json(event: ServiceEvent) -> str:
    payload = asdict(event)
    payload["fields"] = redact_fields(event.fields)
    return json.dumps(payload, sort_keys=True)


def classify_signal_question(question: str) -> str:
    lowered = question.lower()
    if "one request" in lowered or "what happened" in lowered:
        return "log"
    if "rate" in lowered or "how many" in lowered or "average" in lowered:
        return "metric"
    if "send traffic" in lowered or "alive" in lowered or "ready" in lowered:
        return "health-check"
    return "needs-human-review"


class ObservabilityMentalModelTests(unittest.TestCase):
    def test_event_json_redacts_sensitive_fields(self) -> None:
        event = ServiceEvent(
            timestamp="2026-05-04T12:00:00Z",
            level="INFO",
            service="orders-api",
            operation="create_order",
            status="ok",
            duration_ms=87,
            fields={"request_id": "req-100", "token": "secret-value"},
        )
        payload = json.loads(event_to_json(event))
        self.assertEqual(payload["fields"]["token"], "***REDACTED***")
        self.assertEqual(payload["fields"]["request_id"], "req-100")

    def test_question_classifier_selects_signal_type(self) -> None:
        self.assertEqual(classify_signal_question("What happened to one request?"), "log")
        self.assertEqual(classify_signal_question("What is the error rate?"), "metric")
        self.assertEqual(classify_signal_question("Can we send traffic here?"), "health-check")


if __name__ == "__main__":
    unittest.main()

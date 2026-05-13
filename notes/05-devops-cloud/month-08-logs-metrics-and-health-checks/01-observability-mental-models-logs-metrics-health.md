# 01 - Observability Mental Models: Logs, Metrics, And Health

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain observability in everyday language.
- Distinguish logs, metrics, traces, and health checks.
- Choose the right signal for a support question.
- Model a small service event safely with Python.

## 🧠 Layman Explanation

Observability means your program leaves useful clues while it runs. If a service becomes slow, fails a request, or cannot reach a dependency, you should not need to guess blindly. You should have signals that show what happened, when it happened, and how serious it is.

Think of a delivery company. A single package receipt is like a log. A daily count of late deliveries is like a metric. The route history of one package is like a trace. A sign at the dispatch office saying "open" or "closed" is like a health check.

> Mental model: observability turns production support from guessing into reading evidence.

## 🌍 Why This Matters

DevOps and cloud teams often support systems they did not personally write. Good observability helps them answer practical questions quickly.

| Question | Best Signal | Example |
|---|---|---|
| What happened to request `abc123`? | Log | A structured event for that request |
| Are errors increasing? | Metric | Error rate over five minutes |
| Where did one request spend time? | Trace | API to database to cache timing |
| Should traffic be sent here? | Health check | Readiness endpoint response |

This month focuses on logs, metrics, and health checks because they are accessible with the Python standard library and useful in almost every operations role.

## 📚 Concept Walkthrough

Observability has two jobs:

1. Help humans understand a current problem.
2. Help automation decide whether a service is safe to use.

Logs are event records. They should be specific enough to support debugging, but careful enough to avoid leaking secrets. Metrics are numbers over time. They should be cheap to collect and easy to compare. Health checks are small contracts that tell load balancers, deployments, and operators whether the service can do useful work.

The beginner mistake is treating `print()` as observability. A printed message may help while experimenting, but production support needs structured fields, levels, timestamps, status, and redaction rules.

## 💻 Code Example

This example models service events as structured data before they become logs or metrics.

```python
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
```

## ⚠️ Common Mistakes

- Logging secrets because they are "useful for debugging."
- Storing only free-text messages with no stable fields.
- Treating health checks as detailed diagnostic reports.
- Tracking metrics that nobody can explain or act on.
- Waiting for an incident before deciding what evidence the service should emit.

## 💡 Reminder

Observability is not more noise. It is the smallest useful evidence that helps people and automation make better decisions.

## 🧼 Clean-Code Lens

- Represent events with clear field names.
- Redact before writing or exporting data.
- Keep signal-selection logic simple and explainable.
- Avoid hidden global state in code that prepares operational evidence.
- Test the redaction path, not only the happy path.

## 🧪 Practice Tasks

1. Add `customer_email` to the sensitive-key list and explain why it may be private.
2. Add a `WARNING` event for a slow checkout operation.
3. Extend `classify_signal_question()` to recognize trace-like questions.
4. Write one sentence explaining why health checks should be small.

## ✅ Knowledge Check

1. What is the practical difference between a log and a metric?
2. Why is a health check not the right place for a long diagnostic report?
3. Which function redacts sensitive event fields?
4. Why is structured data more useful than plain `print()` output?
5. What signal would you use to answer "Are errors increasing?"

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: event detail versus number over time
  WATCH: health checks are fast operational contracts
  CONSIDER: redact_fields, SENSITIVE_KEYS
  WATCH: stable fields, parsing, filtering, dashboards
  CONSIDER: metric, error rate, time window
END
```

## 🔗 Resources

- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Google Cloud Architecture Center: observability patterns](https://cloud.google.com/architecture/devops/devops-measurement-monitoring-and-observability)

## 🧭 Takeaways

- Logs explain events; metrics summarize behavior; health checks support routing and rollout decisions.
- Useful observability starts with clear questions.
- Safe operational evidence is structured, minimal, and redacted.

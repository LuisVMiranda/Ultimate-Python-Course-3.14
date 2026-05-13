# Safe Inference Service Design Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Assemble a local safe inference service boundary.
- Validate requests, redact sensitive text, classify with a replaceable model, and apply review policy.
- Produce structured responses and privacy-preserving monitoring events.
- Add regression tests for risky service behavior.
- Present a portfolio design with honest production gaps.

## 🧠 Layman Explanation

This capstone is a small practice version of taking an AI idea out of a notebook and putting it behind a responsible product boundary. It does not pretend to be a cloud platform. It shows the pieces that a cloud platform would need to protect.

You will build a deterministic support-ticket inference service design: validate input, redact sensitive text, predict a route, require review for risky cases, and log only safe monitoring facts.

> Key mental model: a production-minded AI capstone proves safety boundaries, not just predictions.

## 🌍 Why This Matters

Employers and teams need AI developers who can think beyond "the model works." Real inference features involve privacy, costs, monitoring, failures, permissions, latency, and human accountability.

This capstone creates portfolio evidence for that mindset. It is small enough to read, but structured enough to discuss in an interview.

## 📚 Concept Walkthrough

| Capstone Boundary | What It Does | Evidence To Show |
|---|---|---|
| Request validation | Rejects bad or oversized input | Contract tests |
| Redaction | Removes simple sensitive patterns | Redaction counts |
| Model interface | Keeps prediction replaceable | Fake model class |
| Policy layer | Requires review for risky outcomes | Review reasons |
| Monitoring event | Records safe service facts | No raw message text |
| Regression tests | Protects important behavior | Unit tests for risk cases |

The capstone should be honest: it demonstrates architecture and safety thinking, not production scale.

## 💻 Code Example

```python
import re
import time
import unittest
from dataclasses import dataclass


EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TOKEN_PATTERN = re.compile(r"\b(?:sk|tok|key)_[A-Za-z0-9_-]{8,}\b")
MAX_MESSAGE_LENGTH = 2_000


@dataclass(frozen=True)
class InferenceRequest:
    request_id: str
    ticket_id: str
    message: str


@dataclass(frozen=True)
class ModelPrediction:
    label: str
    confidence: float


@dataclass(frozen=True)
class InferenceResponse:
    request_id: str
    ticket_id: str
    status: str
    label: str | None
    confidence: float | None
    needs_human_review: bool
    reason: str


@dataclass(frozen=True)
class MonitoringEvent:
    request_id: str
    status: str
    label: str | None
    latency_ms: int
    redaction_count: int
    message_length_bucket: str


class SupportTicketModel:
    def predict(self, redacted_message: str) -> ModelPrediction:
        lowered = redacted_message.lower()
        if "refund" in lowered or "billing" in lowered:
            return ModelPrediction("billing", 0.87)
        if "login" in lowered or "password" in lowered:
            return ModelPrediction("account_access", 0.81)
        return ModelPrediction("general_support", 0.56)


def validate_request(request: InferenceRequest) -> None:
    if not request.request_id.startswith("req-demo-"):
        raise ValueError("invalid_request_id")
    if not request.ticket_id.startswith("demo-"):
        raise ValueError("invalid_ticket_id")
    if len(request.message.strip()) < 20:
        raise ValueError("message_too_short")
    if len(request.message) > MAX_MESSAGE_LENGTH:
        raise ValueError("message_too_long")


def redact_message(message: str) -> tuple[str, int]:
    redacted = message
    redacted, email_count = EMAIL_PATTERN.subn("[REDACTED_EMAIL]", redacted)
    redacted, token_count = TOKEN_PATTERN.subn("[REDACTED_TOKEN]", redacted)
    return redacted, email_count + token_count


def bucket_length(text: str) -> str:
    if len(text) < 80:
        return "short"
    if len(text) < 400:
        return "medium"
    return "long"


def apply_policy(prediction: ModelPrediction) -> tuple[bool, str]:
    if prediction.confidence < 0.70:
        return True, "low_confidence"
    if prediction.label == "billing":
        return True, "sensitive_billing_route"
    return False, "auto_route_allowed"


def monitor(
    request_id: str,
    status: str,
    label: str | None,
    latency_ms: int,
    redaction_count: int,
    redacted_message: str,
) -> MonitoringEvent:
    return MonitoringEvent(
        request_id=request_id,
        status=status,
        label=label,
        latency_ms=latency_ms,
        redaction_count=redaction_count,
        message_length_bucket=bucket_length(redacted_message),
    )


def run_service(
    request: InferenceRequest,
    model: SupportTicketModel,
) -> tuple[InferenceResponse, MonitoringEvent]:
    start = time.perf_counter()
    redacted = ""
    redaction_count = 0
    try:
        validate_request(request)
        redacted, redaction_count = redact_message(request.message)
        prediction = model.predict(redacted)
        needs_review, reason = apply_policy(prediction)
        response = InferenceResponse(
            request_id=request.request_id,
            ticket_id=request.ticket_id,
            status="ok",
            label=prediction.label,
            confidence=round(prediction.confidence, 3),
            needs_human_review=needs_review,
            reason=reason,
        )
    except ValueError as error:
        response = InferenceResponse(
            request_id=request.request_id,
            ticket_id=request.ticket_id,
            status="rejected",
            label=None,
            confidence=None,
            needs_human_review=True,
            reason=str(error),
        )

    latency_ms = round((time.perf_counter() - start) * 1_000)
    event = monitor(
        request.request_id,
        response.status,
        response.label,
        latency_ms,
        redaction_count,
        redacted,
    )
    return response, event


class SafeInferenceServiceTests(unittest.TestCase):
    def test_billing_requires_human_review(self) -> None:
        request = InferenceRequest(
            "req-demo-1",
            "demo-1",
            "Customer alex@example.com asks for a billing refund on an invoice.",
        )
        response, event = run_service(request, SupportTicketModel())
        self.assertTrue(response.needs_human_review)
        self.assertEqual(response.reason, "sensitive_billing_route")
        self.assertEqual(event.redaction_count, 1)

    def test_short_message_is_rejected(self) -> None:
        request = InferenceRequest("req-demo-2", "demo-2", "Too short")
        response, event = run_service(request, SupportTicketModel())
        self.assertEqual(response.status, "rejected")
        self.assertTrue(response.needs_human_review)
        self.assertEqual(event.status, "rejected")

    def test_general_support_low_confidence_gets_review(self) -> None:
        request = InferenceRequest(
            "req-demo-3",
            "demo-3",
            "The customer has a miscellaneous question about the product workflow.",
        )
        response, _event = run_service(request, SupportTicketModel())
        self.assertEqual(response.label, "general_support")
        self.assertTrue(response.needs_human_review)
        self.assertEqual(response.reason, "low_confidence")


request = InferenceRequest(
    "req-demo-99",
    "demo-99",
    "Please help user sam@example.com with a password login problem.",
)

response, event = run_service(request, SupportTicketModel())
print(response)
print(event)
```

The tests are part of the capstone evidence. They protect the behaviors that matter most: sensitive billing review, rejected invalid input, and low-confidence review routing.

## ⚠️ Common Mistakes

- Presenting the capstone as a production deployment.
- Logging raw messages to prove the example works.
- Letting the fake model decide human-review policy.
- Skipping tests for rejection and review cases.
- Ignoring what would change when a real model API is added.

## 💡 Reminder

A strong portfolio capstone says, "Here is the service boundary, here are the safety controls, here are the tests, and here is what is not production-ready yet."

## 🧼 Clean-Code Lens

- Keep validation, redaction, prediction, policy, monitoring, and tests separate.
- Use deterministic fake models for local regression tests.
- Store monitoring records without raw message text.
- Treat review routing as normal output.
- Document production gaps plainly.

## 🧪 Practice Tasks

1. Add a `channel` field and reject unsupported channels.
2. Add a `model_version` field to `MonitoringEvent`.
3. Add a test proving token redaction increments the redaction count.
4. Add a degraded-service path for a model exception.
5. Draft a `Known Production Gaps` section for the portfolio README.

## ✅ Knowledge Check

1. What service boundaries does the capstone include?
2. Why should the fake model not own review policy?
3. Why are rejection tests important?
4. What monitoring fields are useful without storing raw text?
5. What should the portfolio writeup avoid claiming?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: request field, allowlist, validation error
END

TASK 2
BEGIN
  CONSIDER: event dataclass, fake model version, audit context
END

TASK 3
BEGIN
  CONSIDER: token pattern, redaction count, unittest assertion
END

TASK 4
BEGIN
  CONSIDER: try except, status degraded, manual queue reason
END

TASK 5
BEGIN
  CONSIDER: no real auth, no cloud SLA, synthetic data, fake model
END
```

## 🔗 Resources

- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 documentation: `logging`](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 🧭 Takeaways

- A safe inference service design is more than a model call.
- Validation, redaction, policy, monitoring, and tests create professional evidence.
- Human review is a normal output for uncertainty and sensitive categories.
- A credible portfolio capstone explains what is demonstrated and what remains unfinished.

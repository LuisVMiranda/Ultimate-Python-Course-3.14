# From Model Prototype To Inference Service

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a trained model is not the same thing as a usable service.
- Separate preprocessing, prediction, postprocessing, and monitoring boundaries.
- Identify what must be validated before inference.
- Describe safe service behavior for uncertain or invalid requests.
- Build a small local inference boundary with a fake model.

## 🧠 Layman Explanation

A model prototype is like a calculator on your desk. An inference service is more like the customer counter at a bank: it has rules about who can ask, what information is accepted, what answer is returned, what gets recorded, and when a human must step in.

The model is only one part of the service. A professional AI system also needs input validation, privacy rules, monitoring, error handling, and a clear refusal path.

> Key mental model: deployment wraps a model in rules that protect users, operators, and future maintainers.

## 🌍 Why This Matters

Many AI projects fail when a notebook model is moved directly into an app. Real users send messy text, missing fields, private information, unexpected languages, hostile prompts, duplicate requests, and urgent edge cases. The service must handle those conditions consistently.

This month does not teach full cloud deployment. It teaches the design boundary that cloud deployment should protect: a small, testable inference unit that accepts a request, returns a structured response, and records safe operational evidence.

## 📚 Concept Walkthrough

| Service Part | Responsibility | Risk If Missing |
|---|---|---|
| Request contract | Defines required fields and limits | Messy inputs break predictions |
| Preprocessing | Cleans and transforms input | Training-serving mismatch |
| Model boundary | Produces prediction-like output | Hard-to-replace model code |
| Postprocessing | Applies thresholds and review policy | Unsafe automation |
| Monitoring | Records latency, status, and drift hints | Blind failures in production |
| Privacy filter | Reduces raw sensitive data exposure | Logs become a data leak |

An inference service should be boring in the best way: predictable, observable, and honest about uncertainty.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class TicketRequest:
    ticket_id: str
    subject: str
    message: str


@dataclass(frozen=True)
class Prediction:
    label: str
    confidence: float


@dataclass(frozen=True)
class InferenceResponse:
    ticket_id: str
    label: str
    confidence: float
    needs_human_review: bool
    reason: str


class FakeTicketModel:
    def predict(self, text: str) -> Prediction:
        lowered = text.lower()
        if "refund" in lowered or "billing" in lowered:
            return Prediction(label="billing", confidence=0.86)
        if "password" in lowered or "login" in lowered:
            return Prediction(label="account_access", confidence=0.78)
        return Prediction(label="general_support", confidence=0.51)


def validate_request(request: TicketRequest) -> None:
    if not request.ticket_id.startswith("demo-"):
        raise ValueError("This lesson only accepts synthetic demo ticket IDs.")
    if not request.subject.strip():
        raise ValueError("Subject is required.")
    if len(request.message.strip()) < 20:
        raise ValueError("Message must contain enough context for review.")
    if len(request.message) > 2_000:
        raise ValueError("Message is too long for this service boundary.")


def build_model_text(request: TicketRequest) -> str:
    return f"Subject: {request.subject.strip()}\nMessage: {request.message.strip()}"


def apply_review_policy(prediction: Prediction) -> tuple[bool, str]:
    if prediction.confidence < 0.70:
        return True, "low_confidence"
    if prediction.label == "billing":
        return True, "sensitive_business_action"
    return False, "auto_route_allowed"


def run_inference(request: TicketRequest, model: FakeTicketModel) -> InferenceResponse:
    validate_request(request)
    prediction = model.predict(build_model_text(request))
    needs_review, reason = apply_review_policy(prediction)
    return InferenceResponse(
        ticket_id=request.ticket_id,
        label=prediction.label,
        confidence=round(prediction.confidence, 3),
        needs_human_review=needs_review,
        reason=reason,
    )


request = TicketRequest(
    ticket_id="demo-101",
    subject="Login problem",
    message="The customer cannot log in after a password reset attempt.",
)

print(run_inference(request, FakeTicketModel()))
```

The fake model keeps the example deterministic. The important lesson is the boundary: validation, model call, policy, and structured output are separate enough to test.

## ⚠️ Common Mistakes

- Treating a notebook prediction as if it were ready for users.
- Accepting unlimited text or missing fields.
- Returning raw model output without a service-level policy.
- Allowing a model to trigger sensitive actions directly.
- Skipping monitoring because the demo works locally.

## 💡 Reminder

Deploying AI responsibly starts before servers and containers. It starts with a clear inference contract.

## 🧼 Clean-Code Lens

- Keep request validation separate from prediction.
- Keep review policy separate from model code.
- Use structured return types instead of loose dictionaries when teaching boundaries.
- Make uncertain cases normal, not exceptional.
- Prefer synthetic data in public examples.

## 🧪 Practice Tasks

1. Add a `language` field and refuse unsupported languages.
2. Add a `priority` field but require human review for high-priority billing tickets.
3. Add a new fake model rule for shipping questions.
4. Write a short list of fields that should never be logged raw.
5. Explain which function would be easiest to unit test and why.

## ✅ Knowledge Check

1. Why is a model prototype not the same as an inference service?
2. What does the request contract protect?
3. Why should review policy live outside the model class?
4. What makes low confidence a normal service outcome?
5. Why does the lesson use a fake model?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: request field, allowlist, validation error
END

TASK 2
BEGIN
  CONSIDER: priority value, billing label, review reason
END

TASK 3
BEGIN
  CONSIDER: keyword branch, label, confidence
END

TASK 4
BEGIN
  CONSIDER: message text, email, token, account data, private notes
END

TASK 5
BEGIN
  CONSIDER: pure function, small inputs, deterministic output
END
```

## 🔗 Resources

- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

## 🧭 Takeaways

- A safe inference service is a policy boundary around a model.
- Validation, prediction, review policy, and response shaping should be separate.
- Uncertainty should produce a controlled response, not hidden behavior.
- Public AI examples should use synthetic data unless a real data-sharing policy exists.

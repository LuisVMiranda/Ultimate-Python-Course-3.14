# Failure Modes, Fallbacks, And Human Review

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify common AI inference failure modes.
- Design fallback behavior for invalid input, low confidence, and model errors.
- Explain when human review is the safest product behavior.
- Return structured failure statuses instead of vague exceptions.
- Avoid automating sensitive decisions from uncertain predictions.

## 🧠 Layman Explanation

A good elevator has a plan for failure: emergency brakes, alarms, inspections, and doors that refuse to open in unsafe conditions. It does not simply hope every ride goes well.

AI services need the same mindset. Low confidence, missing context, strange input, provider errors, stale models, and risky business actions are not rare surprises. They are normal cases that need designed behavior.

> Key mental model: the failure path is part of the feature.

## 🌍 Why This Matters

Professional AI systems are judged by how they behave under pressure. A classifier that routes normal tickets correctly but mishandles billing disputes, medical text, private account details, or unsupported languages can still be unsafe.

Human review is not a weakness. It is often the correct control when prediction uncertainty meets user impact.

## 📚 Concept Walkthrough

| Failure Mode | Example | Safer Fallback |
|---|---|---|
| Invalid input | Empty message | Reject with contract error |
| Low confidence | Weak model score | Route to human review |
| Sensitive category | Billing or account action | Require approval |
| Model unavailable | Timeout or exception | Use manual queue |
| Unsupported scope | Legal or medical request | Refuse automation |
| Stale behavior | Label distribution changes | Pause rollout and investigate |

Fallbacks should be explicit. "Try anyway" is rarely a good default when people or money are affected.

## 💻 Code Example

```python
from dataclasses import dataclass


SENSITIVE_LABELS = {"billing", "account_security"}
UNSUPPORTED_TERMS = {"lawsuit", "diagnosis", "medical emergency"}


@dataclass(frozen=True)
class ModelResult:
    label: str
    confidence: float


@dataclass(frozen=True)
class ServiceDecision:
    status: str
    label: str | None
    route: str
    reason: str


class UnstableModel:
    def predict(self, message: str) -> ModelResult:
        lowered = message.lower()
        if "timeout" in lowered:
            raise RuntimeError("model_unavailable")
        if "billing" in lowered or "refund" in lowered:
            return ModelResult("billing", 0.88)
        if "security" in lowered or "account takeover" in lowered:
            return ModelResult("account_security", 0.82)
        return ModelResult("general_support", 0.58)


def contains_unsupported_scope(message: str) -> bool:
    lowered = message.lower()
    return any(term in lowered for term in UNSUPPORTED_TERMS)


def decide_route(message: str, model: UnstableModel) -> ServiceDecision:
    cleaned = message.strip()
    if len(cleaned) < 20:
        return ServiceDecision("rejected", None, "caller_fix", "message_too_short")
    if contains_unsupported_scope(cleaned):
        return ServiceDecision("rejected", None, "human_review", "unsupported_scope")

    try:
        result = model.predict(cleaned)
    except RuntimeError:
        return ServiceDecision("degraded", None, "manual_queue", "model_unavailable")

    if result.confidence < 0.70:
        return ServiceDecision("review_required", result.label, "human_review", "low_confidence")
    if result.label in SENSITIVE_LABELS:
        return ServiceDecision("review_required", result.label, "human_review", "sensitive_label")
    return ServiceDecision("ok", result.label, "auto_route", "policy_passed")


examples = [
    "The customer asks about a routine product question with enough context.",
    "The customer wants a billing refund for a duplicate charge.",
    "timeout while trying to classify this synthetic support ticket.",
]

for example in examples:
    print(decide_route(example, UnstableModel()))
```

The service does not hide failures. It turns them into operational decisions that a caller or support team can handle.

## ⚠️ Common Mistakes

- Treating model exceptions as user-visible stack traces.
- Returning a confident answer for unsupported topics.
- Using one global fallback for every failure.
- Considering human review a last-minute manual process.
- Allowing sensitive labels to trigger irreversible actions automatically.

## 💡 Reminder

The safest answer is sometimes "I cannot automate this; route it for review."

## 🧼 Clean-Code Lens

- Represent decisions with explicit statuses and reasons.
- Keep unsupported-scope checks separate from model prediction.
- Handle model exceptions near the service boundary.
- Use named sets for sensitive labels and unsupported terms.
- Make review routing visible to tests and reports.

## 🧪 Practice Tasks

1. Add a `fraud` label and require human review.
2. Add an `unsupported_language` rejection path.
3. Add a `retryable` boolean to `ServiceDecision`.
4. Write three support scenarios where automation should refuse.
5. Explain why model unavailability should not be reported as a successful prediction.

## ✅ Knowledge Check

1. What is a failure mode?
2. Why is low confidence not the same as success?
3. Why should sensitive categories route to human review?
4. What is the difference between rejection and degraded service?
5. Why should fallbacks be part of product design?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: sensitive label set, model branch, review reason
END

TASK 2
BEGIN
  CONSIDER: language field or detection placeholder, reject route
END

TASK 3
BEGIN
  CONSIDER: dataclass field, unavailable model, retry policy
END

TASK 4
BEGIN
  CONSIDER: money, credentials, legal, health, account deletion
END

TASK 5
BEGIN
  CONSIDER: honesty, monitoring, caller behavior, user trust
END
```

## 🔗 Resources

- [Python 3.14 documentation: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)
- [OWASP Top 10 for Large Language Model Applications](https://owasp.org/www-project-top-10-for-large-language-model-applications/)

## 🧭 Takeaways

- Failure behavior should be designed, not improvised.
- Low confidence, unsupported scope, sensitive labels, and model outages need different responses.
- Human review is a safety feature.
- Structured status values make failures easier to monitor and test.

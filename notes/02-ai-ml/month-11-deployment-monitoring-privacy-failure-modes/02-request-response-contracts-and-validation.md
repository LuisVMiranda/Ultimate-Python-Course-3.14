# Request, Response Contracts, And Validation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define request and response contracts for an AI inference boundary.
- Validate required fields, length limits, and supported values.
- Return structured errors without exposing private input.
- Explain why JSON-compatible outputs matter for service integration.
- Keep validation readable and testable.

## 🧠 Layman Explanation

A contract is a shared promise. If a delivery company says, "We need a name, address, and package size," everyone knows what information is required before the delivery can happen.

An inference service contract does the same thing. It tells callers what they must send and what they can expect back. Without that contract, every caller guesses, and every guess becomes a bug.

> Key mental model: validation is the front door of an inference service.

## 🌍 Why This Matters

AI services often sit behind APIs, queues, batch jobs, or internal tools. Those callers need stable shapes: field names, data types, limits, error codes, and response statuses. A clear contract reduces integration bugs and protects the model from inputs it was never designed to handle.

Contract design is also a security practice. If the service accepts arbitrary text, arbitrary file paths, or arbitrary JSON, it becomes easier to leak data, waste compute, or trigger undefined behavior.

## 📚 Concept Walkthrough

| Contract Area | Example Rule | Professional Reason |
|---|---|---|
| Required fields | `ticket_id`, `message` | Prevent incomplete inference |
| Type checks | Strings for text fields | Avoid surprising runtime errors |
| Length limits | Message under 2,000 characters | Control cost, latency, and abuse |
| Allowed values | Known channel names | Prevent policy bypass |
| Error shape | Stable `code` and `message` | Help callers recover safely |
| Output shape | JSON-compatible dictionary | Make service integration predictable |

Contract validation should reject bad input before model work begins. The model should not be your first validator.

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from typing import Any


ALLOWED_CHANNELS = {"email", "chat", "phone"}


@dataclass(frozen=True)
class ValidatedRequest:
    ticket_id: str
    channel: str
    message: str


def reject(code: str, message: str) -> dict[str, Any]:
    return {
        "ok": False,
        "error": {
            "code": code,
            "message": message,
        },
    }


def validate_payload(payload: dict[str, Any]) -> ValidatedRequest:
    ticket_id = payload.get("ticket_id")
    channel = payload.get("channel")
    message = payload.get("message")

    if not isinstance(ticket_id, str) or not ticket_id.startswith("demo-"):
        raise ValueError("invalid_ticket_id")
    if channel not in ALLOWED_CHANNELS:
        raise ValueError("unsupported_channel")
    if not isinstance(message, str):
        raise ValueError("invalid_message_type")

    cleaned_message = message.strip()
    if len(cleaned_message) < 20:
        raise ValueError("message_too_short")
    if len(cleaned_message) > 2_000:
        raise ValueError("message_too_long")

    return ValidatedRequest(
        ticket_id=ticket_id,
        channel=channel,
        message=cleaned_message,
    )


def classify_request(request: ValidatedRequest) -> dict[str, Any]:
    lowered = request.message.lower()
    label = "account_access" if "login" in lowered or "password" in lowered else "general_support"
    return {
        "ok": True,
        "ticket_id": request.ticket_id,
        "prediction": {
            "label": label,
            "confidence": 0.74,
            "needs_human_review": label == "general_support",
        },
    }


def handle_payload(payload: dict[str, Any]) -> dict[str, Any]:
    try:
        request = validate_payload(payload)
    except ValueError as error:
        return reject(str(error), "Request did not match the inference contract.")
    return classify_request(request)


payload = {
    "ticket_id": "demo-202",
    "channel": "chat",
    "message": "The user cannot log in after resetting their password.",
}

print(json.dumps(handle_payload(payload), indent=2, sort_keys=True))
```

The error response does not echo the raw message. Callers get a stable code, but private text stays out of the error body.

## ⚠️ Common Mistakes

- Letting model code parse raw API payloads directly.
- Returning a different response shape for every error.
- Echoing user text inside error messages.
- Allowing unlimited payload size because the example is small.
- Treating JSON compatibility as an afterthought.

## 💡 Reminder

A good service contract makes correct use easy and incorrect use obvious.

## 🧼 Clean-Code Lens

- Put supported values in named constants.
- Return stable error codes, not long stack traces.
- Convert loose payloads into typed internal records.
- Avoid raw private values in errors.
- Keep validation before expensive work.

## 🧪 Practice Tasks

1. Add an `account_age_days` field and require a non-negative integer.
2. Add a `source` field with an allowlist of `internal_demo` and `synthetic_test`.
3. Add a `request_id` to every success and error response.
4. Write two invalid payload examples and their expected error codes.
5. Explain why the service should not include the full message in the error response.

## ✅ Knowledge Check

1. What is a request contract?
2. Why should validation happen before model inference?
3. Why should error responses use stable codes?
4. Why should error messages avoid raw user text?
5. What does JSON compatibility make easier?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: isinstance integer, value >= 0, validation error
END

TASK 2
BEGIN
  CONSIDER: allowlist, unknown value, synthetic-only policy
END

TASK 3
BEGIN
  CONSIDER: payload field, reject output, success output
END

TASK 4
BEGIN
  CONSIDER: unsupported channel, short message, expected code
END

TASK 5
BEGIN
  CONSIDER: privacy, logs, support screenshots, least disclosure
END
```

## 🔗 Resources

- [Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: `typing`](https://docs.python.org/3.14/library/typing.html)
- [Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP API Security Top 10](https://owasp.org/www-project-api-security/)

## 🧭 Takeaways

- Contracts define what the service accepts and returns.
- Validation protects reliability, privacy, cost, and security.
- Stable error shapes help callers recover.
- Raw input should not be copied into errors by default.

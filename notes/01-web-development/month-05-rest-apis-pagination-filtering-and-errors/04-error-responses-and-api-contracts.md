# Error Responses and API Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why API errors should have a stable JSON shape.
- Separate validation errors from missing resources and server failures.
- Build an `ApiError` value that carries status, code, message, and details.
- Avoid exposing stack traces or secret values in API responses.
- Use consistent errors as part of the API contract.

## 🧠 Layman Explanation

An API error is like a rejection note from a form office. "No" is not enough. The client needs to know what failed, whether the request can be fixed, and which field needs attention.

> Key mental model: a good error response helps the client recover without exposing the server's private internals.

Errors should be boring and predictable. If one endpoint returns `{"error": "bad"}` and another returns `{"message": ["title missing"]}`, client code becomes messy.

## 🌍 Why This Matters

In professional APIs, errors affect user experience, debugging, monitoring, and security. A mobile app may show validation messages beside fields. An integration partner may retry only certain failures. A logging system may count `not_found` separately from `validation_error`.

At the same time, error responses must not reveal secrets, SQL statements, stack traces, filesystem paths, or raw exception messages from unsafe boundaries.

## 📚 Concept Walkthrough

| Situation | Status | Error Code | Client Action |
|---|---:|---|---|
| Body is not valid JSON | `400` | `invalid_json` | Fix request format |
| Required field missing | `422` | `validation_error` | Show field message |
| Note ID does not exist | `404` | `not_found` | Show missing state |
| Method unsupported | `405` | `method_not_allowed` | Use allowed method |
| Unexpected bug | `500` | `internal_error` | Show generic failure |

| Error Field | Purpose |
|---|---|
| `code` | Stable machine-readable identifier |
| `message` | Human-readable summary |
| `details` | Field-level or contextual hints |

## 💻 Code Example

```python
from dataclasses import dataclass, field
from http import HTTPStatus
import json


@dataclass(frozen=True)
class ApiError(Exception):
    status: HTTPStatus
    code: str
    message: str
    details: dict[str, str] = field(default_factory=dict)

    def to_payload(self) -> dict[str, object]:
        payload: dict[str, object] = {
            "error": {
                "code": self.code,
                "message": self.message,
            }
        }
        if self.details:
            payload["error"]["details"] = self.details
        return payload


def parse_json_object(raw_body: str) -> dict[str, object]:
    try:
        value = json.loads(raw_body)
    except json.JSONDecodeError as exc:
        raise ApiError(
            HTTPStatus.BAD_REQUEST,
            "invalid_json",
            "Request body must be valid JSON.",
        ) from exc

    if not isinstance(value, dict):
        raise ApiError(
            HTTPStatus.BAD_REQUEST,
            "invalid_json_object",
            "Request body must be a JSON object.",
        )
    return value


def validate_note_payload(payload: dict[str, object]) -> dict[str, str]:
    errors: dict[str, str] = {}
    title = str(payload.get("title", "")).strip()
    body = str(payload.get("body", "")).strip()
    tag = str(payload.get("tag", "")).strip().lower()

    if not title:
        errors["title"] = "Title is required."
    if len(title) > 80:
        errors["title"] = "Title must be 80 characters or fewer."
    if not body:
        errors["body"] = "Body is required."
    if tag not in {"career", "python", "database", "web"}:
        errors["tag"] = "Tag must be one of the allowed public tags."

    if errors:
        raise ApiError(
            HTTPStatus.UNPROCESSABLE_CONTENT,
            "validation_error",
            "Request body failed validation.",
            errors,
        )

    return {"title": title, "body": body, "tag": tag}


def handle_create_note(raw_body: str) -> tuple[int, dict[str, object]]:
    try:
        payload = parse_json_object(raw_body)
        clean = validate_note_payload(payload)
    except ApiError as exc:
        return exc.status.value, exc.to_payload()

    return HTTPStatus.CREATED.value, {"data": {"id": 10, **clean}}
```

This example returns raw dictionaries so tests can inspect them directly. A server adapter can turn them into JSON bytes later.

## ⚠️ Common Mistakes

- Returning raw exception strings to API clients.
- Using one vague error code for every failure.
- Hiding field-level validation details.
- Returning `500 Internal Server Error` for client mistakes.
- Making error shapes different on every endpoint.

## 💡 Reminder

The client should learn what it can safely do next; it should not learn how your server is built inside.

## 🧼 Clean-Code Lens

- Use a small `ApiError` object for deliberate failures.
- Keep machine-readable `code` values stable.
- Put field-specific validation messages under `details`.
- Log internal exceptions separately from public API responses.
- Keep generic `500` messages boring and non-revealing.

## 🧪 Practice Tasks

1. Add a `content_too_large` error for request bodies over a chosen size.
2. Create an error payload for an unsupported `sort` query parameter.
3. Rewrite a raw `ValueError` response into an `ApiError`.
4. Make a table of which errors a client can fix and which it cannot.
5. Explain why stack traces belong in logs, not JSON responses.

## ✅ Knowledge Check

1. What is the purpose of an error `code`?
2. Why is `422 Unprocessable Content` useful for validation failures?
3. Why should public errors avoid raw exception text?
4. What should `details` contain?
5. When should an API return a generic `500` response?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: status, stable code, field details, safe public message
  WATCH: stack traces, secrets, raw SQL, inconsistent shapes
END

KNOWLEDGE CHECK
BEGIN
  CONSIDER: machine readability, validation, privacy, recoverability, server bug
END
```

## 🔗 Resources

- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [MDN HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)

## 🧭 Takeaways

- Error responses are part of the API contract.
- Client mistakes and server failures should not look the same.
- Validation errors need field-level details.
- Secure APIs avoid exposing internal exception details.

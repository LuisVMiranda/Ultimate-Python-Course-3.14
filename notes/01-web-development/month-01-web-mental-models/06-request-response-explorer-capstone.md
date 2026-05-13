# 06 - Request/Response Explorer Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small request/response explorer from the month concepts.
- Validate method, URL, headers, and optional JSON body.
- Return a structured response summary.
- Write tests for valid and invalid request examples.
- Explain the privacy and safety limits of a learning tool.

## 🧠 Layman Explanation

The capstone is a practice inspection desk. A request comes in as text and small pieces of metadata. Your program checks the pieces, explains what they mean, and returns a response summary that a beginner can read.

> Mental model: a good web tool makes hidden request details visible without exposing private data.

## 🌍 Why This Matters

Frameworks hide many details for good reasons. But if you never learn the details, debugging becomes guesswork. This capstone builds professional instincts:

- Parse before using input.
- Validate before trusting input.
- Return specific status outcomes.
- Keep logs and summaries privacy-aware.
- Test behavior without depending on a live network.

The project can become portfolio evidence because it shows HTTP fundamentals, clean functions, validation, safe error handling, and tests.

## 📚 Capstone Requirements

| Requirement | Expected Behavior |
|---|---|
| Method validation | Accept `GET`, `POST`, `PUT`, `PATCH`, and `DELETE`; reject others. |
| URL parsing | Use `urllib.parse.urlsplit()` and `parse_qs()`. |
| JSON parsing | Parse body only when body text is present. |
| Header redaction | Redact `Authorization`, `Cookie`, `Set-Cookie`, and `X-API-Key`. |
| Response summary | Return status, path, query, safe headers, and body validity. |
| Tests | Cover valid URL, repeated query parameters, invalid method, invalid JSON, and redaction. |

## 💻 Starter Design

The example below gives a clean architecture shape without being a full final solution.

```python
import json
from dataclasses import dataclass
from http import HTTPStatus
from urllib.parse import parse_qs, urlsplit


ALLOWED_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}
SENSITIVE_HEADERS = {"authorization", "cookie", "set-cookie", "x-api-key"}


@dataclass(frozen=True)
class RequestInput:
    method: str
    url: str
    headers: dict[str, str]
    body: str = ""


def redact_headers(headers: dict[str, str]) -> dict[str, str]:
    redacted: dict[str, str] = {}

    for name, value in headers.items():
        if name.lower() in SENSITIVE_HEADERS:
            redacted[name] = "<redacted>"
        else:
            redacted[name] = value

    return redacted


def parse_optional_json(raw_body: str) -> tuple[bool, object | None, str]:
    if not raw_body.strip():
        return True, None, "No body supplied"

    try:
        return True, json.loads(raw_body), "Body contains valid JSON"
    except json.JSONDecodeError:
        return False, None, "Body must be valid JSON"


def explore_request(request: RequestInput) -> tuple[HTTPStatus, dict[str, object]]:
    method = request.method.upper()
    if method not in ALLOWED_METHODS:
        return HTTPStatus.METHOD_NOT_ALLOWED, {
            "ok": False,
            "error": "Unsupported method",
        }

    parsed = urlsplit(request.url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        return HTTPStatus.BAD_REQUEST, {
            "ok": False,
            "error": "URL must include http or https and a host",
        }

    body_ok, parsed_body, body_message = parse_optional_json(request.body)
    if not body_ok:
        return HTTPStatus.BAD_REQUEST, {
            "ok": False,
            "error": body_message,
        }

    return HTTPStatus.OK, {
        "ok": True,
        "method": method,
        "scheme": parsed.scheme,
        "host": parsed.netloc,
        "path": parsed.path or "/",
        "query": parse_qs(parsed.query, keep_blank_values=True),
        "headers": redact_headers(request.headers),
        "body_summary": body_message,
        "parsed_body_type": type(parsed_body).__name__,
    }
```

## 🧪 Test Strategy

Use tests to protect the behavior, especially the edge cases.

```python
from http import HTTPStatus


def test_rejects_unknown_method() -> None:
    request = RequestInput(
        method="TRACE",
        url="https://example.com/demo",
        headers={},
    )

    status, summary = explore_request(request)

    assert status == HTTPStatus.METHOD_NOT_ALLOWED
    assert summary["ok"] is False


def test_redacts_sensitive_headers() -> None:
    request = RequestInput(
        method="GET",
        url="https://example.com/demo",
        headers={"Authorization": "Bearer secret", "Accept": "application/json"},
    )

    status, summary = explore_request(request)

    assert status == HTTPStatus.OK
    assert summary["headers"]["Authorization"] == "<redacted>"
    assert summary["headers"]["Accept"] == "application/json"
```

These examples use plain assertions for readability. In a project, place them in a test file and run them with your chosen test runner.

## 🔐 Security And Privacy Review

The capstone must teach safe instincts:

| Risk | Example | Required Guardrail |
|---|---|---|
| Secret headers | `Authorization: Bearer ...` | Redact before display or logging. |
| Private query values | `?email=person@example.com` | Warn learners not to log blindly. |
| Invalid JSON | `{bad` | Return `400`, not a traceback. |
| Unsupported methods | `TRACE` | Reject with `405`. |
| Misleading URLs | Missing host or scheme | Return `400`. |

## ⚠️ Common Mistakes

- Building one giant function that parses, validates, logs, and displays everything.
- Treating invalid JSON as a server crash.
- Showing secret headers in the response summary.
- Forgetting that repeated query parameters are valid.
- Returning plain strings when structured data would be easier to test.

## 💡 Reminder

The capstone is finished when behavior is explainable, testable, and safe with bad input.

## 🧼 Clean-Code Lens

- Keep `redact_headers()`, `parse_optional_json()`, and `explore_request()` separate.
- Use dataclasses to make request data explicit.
- Use `HTTPStatus` instead of unexplained numeric codes.
- Keep response summaries structured.
- Test both successful and rejected requests.

## 🧪 Practice Tasks

1. Add a CLI wrapper that reads method and URL arguments with `argparse`.
2. Add a `--body-file` option that reads JSON text from a local file.
3. Add tests for repeated query parameters and invalid JSON.
4. Add a README section explaining privacy limits and local-only usage.
5. Add a small sample transcript showing a valid request and rejected request.

## ✅ Knowledge Check

1. Why does the capstone parse the URL before using its parts?
2. Why should unsupported methods return `405` instead of `500`?
3. Why is header redaction part of the project requirements?
4. What behavior should a malformed JSON body produce?
5. Why are small helper functions easier to test than one large handler?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: argparse, Path.read_text, urlsplit, json.loads, tests
  WATCH: validate file paths and never print secret header values
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: structured parsing, client error, privacy, bad request, isolated behavior
END
```

## 🔗 Resources

- [Python 3.14 `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `http.HTTPStatus`](https://docs.python.org/3.14/library/http.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [MDN: HTTP messages](https://developer.mozilla.org/en-US/docs/Web/HTTP/Messages)

## 🧭 Takeaways

- A request explorer is a strong first web project because it exposes fundamentals.
- URL parsing, JSON parsing, and header redaction should be separate concerns.
- Bad input should produce clear client errors, not crashes.
- Tests should cover both ordinary and risky inputs.
- This month prepares learners for routing and frameworks in Month 02.

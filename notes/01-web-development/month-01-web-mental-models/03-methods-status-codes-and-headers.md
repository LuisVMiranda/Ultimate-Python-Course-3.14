# 03 - Methods, Status Codes, And Headers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain HTTP methods as request intentions.
- Choose basic status codes for common outcomes.
- Describe what headers do in requests and responses.
- Use Python's `http.HTTPStatus` for readable status names.
- Avoid leaking sensitive header values in logs.

## 🧠 Layman Explanation

If a URL is the address, the HTTP method is the verb. It tells the server what the client is trying to do: read, create, update, or delete something.

Status codes are the server's short answer. They let software react without reading a long paragraph.

> Mental model: methods describe intent; status codes describe outcome; headers describe metadata.

## 🌍 Why This Matters

Professional web systems are maintained by people and programs. Clear methods and status codes help both:

- Frontend code can show the right message.
- API clients can retry only appropriate failures.
- Logs can group failures by category.
- Tests can assert behavior precisely.
- Documentation can explain the service contract.

Headers matter because much of the web runs on metadata: content type, authorization, cookies, caching, request IDs, accepted formats, and security policies.

## 📚 Concept Walkthrough

| Method | Common Meaning | Safe To Repeat? | Example |
|---|---|---:|---|
| `GET` | Read a resource | Usually yes | Show a note. |
| `POST` | Create or submit data | Usually no | Create a note. |
| `PUT` | Replace a resource | Often yes if designed well | Replace a profile. |
| `PATCH` | Partially update | Depends | Change one setting. |
| `DELETE` | Remove a resource | Should be intentional | Delete a draft. |

Status codes are grouped by the first digit:

| Range | Meaning | Example |
|---|---|---|
| `2xx` | Success | `200 OK`, `201 Created` |
| `3xx` | Redirection | `302 Found` |
| `4xx` | Client-side problem | `400 Bad Request`, `404 Not Found` |
| `5xx` | Server-side problem | `500 Internal Server Error` |

## 💻 Code Example

Python's `HTTPStatus` makes response code intent easier to read than bare numbers.

```python
from http import HTTPStatus


ALLOWED_METHODS = {"GET", "POST"}


def classify_request(method: str, path: str) -> tuple[HTTPStatus, str]:
    normalized_method = method.upper()

    if normalized_method not in ALLOWED_METHODS:
        return HTTPStatus.METHOD_NOT_ALLOWED, "Method not allowed"

    if path == "/health" and normalized_method == "GET":
        return HTTPStatus.OK, "Service is healthy"

    if path == "/messages" and normalized_method == "POST":
        return HTTPStatus.CREATED, "Message accepted"

    return HTTPStatus.NOT_FOUND, "Route not found"


status, message = classify_request("get", "/health")
print(status.value)
print(status.phrase)
print(message)
```

The function returns a status and message without knowing whether the caller is a browser, a test, or a future framework route.

## 📬 Header Example

Headers are key/value metadata. Some are safe to log in limited form; others must be protected.

```python
SENSITIVE_HEADERS = {"authorization", "cookie", "set-cookie", "x-api-key"}


def redact_headers(headers: dict[str, str]) -> dict[str, str]:
    safe_headers: dict[str, str] = {}

    for name, value in headers.items():
        normalized_name = name.lower()
        if normalized_name in SENSITIVE_HEADERS:
            safe_headers[name] = "<redacted>"
        else:
            safe_headers[name] = value

    return safe_headers


incoming_headers = {
    "Accept": "application/json",
    "Authorization": "Bearer secret-token",
}

print(redact_headers(incoming_headers))
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Using `GET` for destructive work | Links and refreshes can repeat it | Use state-changing methods for changes. |
| Returning `200` for every outcome | Clients cannot distinguish errors | Use specific status codes. |
| Logging `Authorization` headers | Token leakage | Redact sensitive headers. |
| Comparing methods case-sensitively without normalization | `get` fails unexpectedly | Normalize at the boundary. |

## 💡 Reminder

Good HTTP design makes the system easier to test, document, monitor, and debug.

## 🧼 Clean-Code Lens

- Use named status constants instead of unexplained numbers.
- Keep method allowlists explicit.
- Normalize input once near the boundary.
- Redact sensitive headers before logging.
- Test success, unsupported method, and missing route cases.

## 🧪 Practice Tasks

1. Add support for `GET /messages` returning an `OK` status.
2. Add a `DELETE /messages` case that returns `METHOD_NOT_ALLOWED`.
3. Extend `redact_headers()` to protect `X-Auth-Token`.
4. Write three test case names for method/status behavior.

## ✅ Knowledge Check

1. What does an HTTP method describe?
2. What does a status code describe?
3. Why is `HTTPStatus.OK` clearer than writing only `200`?
4. Which header examples should usually be redacted?
5. Why should destructive work avoid `GET`?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: method allowlist, path, HTTPStatus, redaction set
  WATCH: method normalization and sensitive headers
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: intent, outcome, named constants, authorization/cookies, repeatable reads
END
```

## 🔗 Resources

- [Python 3.14 `http.HTTPStatus`](https://docs.python.org/3.14/library/http.html)
- [Python 3.14 `http.server` handler attributes](https://docs.python.org/3.14/library/http.server.html)
- [MDN: HTTP request methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods)
- [MDN: HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)

## 🧭 Takeaways

- Methods communicate request intent.
- Status codes communicate response outcome.
- Headers carry metadata, including sensitive data.
- Named constants improve readability.
- Secure logging starts with redaction.

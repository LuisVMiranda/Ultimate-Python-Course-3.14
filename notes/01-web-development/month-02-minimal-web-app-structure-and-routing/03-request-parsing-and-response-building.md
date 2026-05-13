# Request Parsing And Response Building

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Parse request paths and query strings with `urllib.parse`.
- Build response objects that include status, headers, and body text.
- Explain why URL parsing still needs validation.
- Keep body-size and content-type rules explicit for local form-like input.

## 🧠 Layman Explanation

An HTTP request arrives as a packed envelope. The method says the type of action. The path says where the action is aimed. The query string adds small options. The body may carry submitted data. Before the app can behave responsibly, it must unpack the envelope carefully.

> Key mental model: parsing changes text into structure; validation decides whether that structure is acceptable.

## 🌍 Why This Matters

Web apps process untrusted input all day. A browser, script, test tool, proxy, or attacker can send unexpected paths, giant bodies, odd query strings, or misleading headers. Professional code does not trust input just because Python parsed it.

Python's `urllib.parse` documentation explicitly warns that URL parsing functions do not perform validation. That warning matters for routing, redirects, file paths, filters, and any later feature that builds links.

## 📚 Concept Walkthrough

| Input Piece | Parsing Tool | Validation Question |
|---|---|---|
| Raw path and query | `urlsplit()` | Is the path one the app supports? |
| Query string | `parse_qs()` | Are only expected fields present? |
| Form body | `parse_qs()` for URL-encoded text | Is the body small enough and decoded correctly? |
| Response body | UTF-8 encoding | Did we send the matching content type and length? |
| Status code | `HTTPStatus` | Does the code match the outcome? |

## 💻 Code Example

This example parses a raw target like `/notes?tag=python` into a request object and builds a response with safe defaults.

```python
from dataclasses import dataclass, field
from http import HTTPStatus
from urllib.parse import parse_qs, urlsplit


MAX_BODY_BYTES = 20_000


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    query: dict[str, list[str]]
    body: str = ""
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: str
    headers: dict[str, str] = field(default_factory=dict)

    def encoded_body(self) -> bytes:
        return self.body.encode("utf-8")


def parse_target(method: str, target: str) -> Request:
    parts = urlsplit(target)
    query = parse_qs(parts.query, keep_blank_values=True, max_num_fields=20)
    path = parts.path or "/"
    return Request(method=method.upper(), path=path, query=query)


def text_response(message: str, status: HTTPStatus = HTTPStatus.OK) -> Response:
    return Response(
        status=status,
        content_type="text/plain; charset=utf-8",
        body=message,
        headers={"Cache-Control": "no-store"},
    )


request = parse_target("get", "/notes?tag=python&tag=web")
response = text_response(f"Filtering by: {request.query.get('tag', [])}")
print(request)
print(response.status, len(response.encoded_body()))
```

When this shape is connected to `BaseHTTPRequestHandler`, the adapter reads server fields, creates `Request`, calls the app, and writes `Response`. The rest of the app can stay normal Python.

## ⚠️ Common Mistakes

- Assuming `urlsplit()` proves that a URL or path is safe.
- Calling `parse_qs()` without a `max_num_fields` limit for untrusted input.
- Ignoring character encoding and sending bytes without a declared charset.
- Reading request bodies with no maximum size.
- Building redirect or file paths from unvalidated user input.

## 💡 Reminder

Parsed input is still untrusted input.

## 🧼 Clean-Code Lens

- Normalize request data once at the boundary.
- Keep size limits as named constants.
- Use `HTTPStatus` for readable response codes.
- Return response objects from handlers instead of writing directly to sockets.
- Add cache, content-type, and content-length decisions in one response-writing boundary.

## 🧪 Practice Tasks

1. Parse `/notes?tag=python&sort=newest` and identify the path and query values.
2. Add a validation function that accepts only `/`, `/notes`, and `/notes/new`.
3. Explain why `max_num_fields` is useful for query parsing.
4. Add a helper for HTML responses with `text/html; charset=utf-8`.

## ✅ Knowledge Check

1. What does `urlsplit()` do, and what does it not do?
2. Why should query parsing include a field limit?
3. Why is `method.upper()` useful at the request boundary?
4. What is the purpose of `encoded_body()`?
5. Which part of the app should know how to write bytes to the client?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  COMPARE: split components, no trust decision
END

QUESTION 2
BEGIN
  CONSIDER: resource exhaustion, defensive parsing
END

QUESTION 3
BEGIN
  LOOK_AT: normalization, route keys, predictable matching
END

QUESTION 4
BEGIN
  CONSIDER: HTTP sends bytes, body starts as text
END

QUESTION 5
BEGIN
  ANSWER_WITH: server adapter boundary
END
```

## 🔗 Resources

- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `http.server.BaseHTTPRequestHandler` documentation](https://docs.python.org/3.14/library/http.server.html#http.server.BaseHTTPRequestHandler)
- [Python 3.14 `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)

## 🧭 Takeaways

- Request parsing is a boundary step, not a permission slip.
- Response objects make app behavior easier to test.
- Size limits and field limits are normal defensive web programming.


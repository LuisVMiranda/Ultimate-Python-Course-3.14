# Resource Routes, Methods, and Handlers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Match HTTP methods and paths to small Python handler functions.
- Keep route parsing separate from application behavior.
- Use `urllib.parse` to inspect request paths and query strings.
- Return `405 Method Not Allowed` when the resource exists but the method is wrong.
- Design handlers that are easy to test without starting a web server.

## 🧠 Layman Explanation

A route table is like a receptionist's instruction sheet. If someone asks for "GET `/notes`", the receptionist sends that request to the function that lists notes. If someone asks for "POST `/notes`", the receptionist sends it to the function that creates a note.

> Key mental model: routing decides where a request goes; a handler decides what happens there.

Beginners often put all web behavior in one large `if` block. That works for a tiny demo, but it quickly becomes difficult to test, extend, and review. Professional code keeps routing, parsing, validation, and business behavior in separate pieces.

## 🌍 Why This Matters

APIs grow by adding endpoints. A route table lets developers see what the API supports without reading every branch of a giant function. It also helps reviewers notice missing status codes, accidental public routes, and inconsistent naming.

In real teams, route handlers often become the boundary between HTTP details and service logic. That boundary is where security checks, validation, logging, and error handling must be deliberate.

## 📚 Concept Walkthrough

| Layer | Responsibility | Should Avoid |
|---|---|---|
| Router | Match method and path | Business rules |
| Handler | Coordinate one endpoint | Raw database details everywhere |
| Service | Apply application behavior | HTTP-only assumptions |
| Serializer | Shape output JSON | Mutating stored records |
| Repository | Read and write storage | Knowing about status codes |

For this course stage, you can use exact route matching and a small dynamic route helper. Frameworks later automate this, but the concepts remain the same.

## 💻 Code Example

```python
from dataclasses import dataclass
from http import HTTPMethod, HTTPStatus
from urllib.parse import parse_qs, urlparse
import json


@dataclass(frozen=True)
class Request:
    method: str
    target: str
    body: str = ""


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    payload: dict[str, object]

    def to_json(self) -> str:
        return json.dumps(self.payload, indent=2, sort_keys=True)


def list_notes(query: dict[str, list[str]]) -> Response:
    tag = query.get("tag", [""])[0].strip()
    data: list[dict[str, object]] = [
        {"id": 1, "title": "API plan", "tag": "career"},
        {"id": 2, "title": "SQLite migration notes", "tag": "database"},
    ]

    if tag:
        data = [note for note in data if note["tag"] == tag]

    return Response(HTTPStatus.OK, {"data": data, "meta": {"count": len(data)}})


def create_note(body: str) -> Response:
    if not body.strip():
        return Response(
            HTTPStatus.BAD_REQUEST,
            {"error": {"code": "empty_body", "message": "Request body is required."}},
        )
    return Response(HTTPStatus.CREATED, {"data": {"id": 3, "status": "created"}})


def not_found() -> Response:
    return Response(
        HTTPStatus.NOT_FOUND,
        {"error": {"code": "not_found", "message": "Route was not found."}},
    )


def method_not_allowed(allowed: list[str]) -> Response:
    return Response(
        HTTPStatus.METHOD_NOT_ALLOWED,
        {
            "error": {
                "code": "method_not_allowed",
                "message": f"Allowed methods: {', '.join(allowed)}.",
            }
        },
    )


def dispatch(request: Request) -> Response:
    parsed = urlparse(request.target)
    query = parse_qs(parsed.query, keep_blank_values=True)

    if parsed.path == "/notes":
        if request.method == HTTPMethod.GET:
            return list_notes(query)
        if request.method == HTTPMethod.POST:
            return create_note(request.body)
        return method_not_allowed([HTTPMethod.GET, HTTPMethod.POST])

    return not_found()


response = dispatch(Request(method="GET", target="/notes?tag=career"))
print(response.status.value)
print(response.to_json())
```

The handler functions are ordinary Python functions. You can test them without binding a port, opening a browser, or making real network requests.

## ⚠️ Common Mistakes

- Parsing query strings manually with string splitting.
- Returning `404 Not Found` when the path exists but the HTTP method is wrong.
- Letting handlers grow until they contain routing, validation, SQL, and formatting.
- Treating route names as permanent database table names.
- Forgetting that paths and query strings are user input.

## 💡 Reminder

Small handlers make API behavior easier to test and safer to change.

## 🧼 Clean-Code Lens

- Use a `Request` value object in examples so handlers are not tied to server internals.
- Use `urllib.parse.urlparse()` and `parse_qs()` instead of custom parsing.
- Keep route checks readable before introducing advanced abstractions.
- Return structured `Response` objects from handlers.
- Keep dynamic path parsing narrow and explicit.

## 🧪 Practice Tasks

1. Add a `GET /health` route that returns `{"status": "ok"}`.
2. Add `GET /notes/1` support using a helper that extracts a numeric ID.
3. Return `405 Method Not Allowed` for `DELETE /notes`.
4. Refactor a long route branch into two smaller handler functions.
5. Write down which layer should validate a required `title` field.

## ✅ Knowledge Check

1. What is the router responsible for?
2. Why should query strings be parsed with a library function?
3. When is `405 Method Not Allowed` more accurate than `404 Not Found`?
4. Why are ordinary handler functions easier to test?
5. What risk appears when a handler directly mixes SQL, JSON, and routing?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: route table, exact path, allowed methods, helper extraction
  WATCH: raw string parsing, handler size, user-controlled path data
END

KNOWLEDGE CHECK
BEGIN
  CONSIDER: dispatch, parse_qs, method contract, test seam, separation
END
```

## 🔗 Resources

- [Official Python `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python `http.HTTPMethod` and `HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [MDN HTTP request methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Methods)

## 🧭 Takeaways

- Routing and handler behavior are different responsibilities.
- HTTP methods are part of the route contract.
- Query strings are untrusted input and should be parsed deliberately.
- Handler functions should stay small enough to test directly.

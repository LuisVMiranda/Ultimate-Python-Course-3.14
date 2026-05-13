# HTTP Interface and Service Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Keep HTTP handlers thin and readable.
- Convert request data into validated service inputs.
- Return consistent JSON responses and status codes.
- Explain why service functions should be testable without a running server.
- Avoid leaking private details through errors.

## 🧠 Layman Explanation

An HTTP handler is the front desk. It receives visitors, checks what they are asking for, sends the request to the right worker, and gives back a clear answer. The front desk should not do every job in the building.

> Key mental model: routes translate web traffic; services do the app's work.

When handlers grow too much, every feature becomes harder to test. When services are clean, the same workflow can be tested directly, used by an API, or later moved behind a framework.

## 🌍 Why This Matters

Backend jobs often involve frameworks, but the professional idea is framework-independent: parse request, validate input, call workflow, return response. Learners who understand this boundary can move from standard-library examples to Flask, Django, FastAPI, or other tools more confidently.

This lesson uses WSGI only as a learning interface. The Python documentation describes `wsgiref` as a reference implementation, not a production server.

## 📚 Concept Walkthrough

| Layer | Job | Should Avoid |
|---|---|---|
| HTTP handler | Parse method, path, body, and headers | Business rules hidden in route code |
| Service function | Run the workflow | Raw HTTP environment details |
| Repository | Read and write data | Response formatting |
| Response helper | Build status, headers, and body | Database queries |
| Error mapper | Convert known errors to public responses | Exposing stack traces or secrets |

Use a small response contract:

| Situation | Status | Body Shape |
|---|---:|---|
| Created | 201 | `{"data": {...}}` |
| Validation error | 400 | `{"error": {"code": "...", "message": "..."}}` |
| Not found | 404 | `{"error": {"code": "not_found", "message": "..."}}` |
| Unexpected error | 500 | Generic public message, private log entry |

## 💻 Code Example

This example shows the boundary shape without starting a real server.

```python
from dataclasses import dataclass
import json
from typing import Callable
from wsgiref.util import setup_testing_defaults


@dataclass(frozen=True)
class Response:
    status: str
    headers: list[tuple[str, str]]
    body: dict[str, object]


def json_response(status_code: int, reason: str, body: dict[str, object]) -> Response:
    return Response(
        status=f"{status_code} {reason}",
        headers=[("Content-Type", "application/json; charset=utf-8")],
        body=body,
    )


def create_task_service(payload: dict[str, object]) -> dict[str, object]:
    title = str(payload.get("title", "")).strip()
    if not title:
        raise ValueError("Title is required.")
    return {"id": 1, "title": title, "status": "open"}


def handle_create_task(body_text: str) -> Response:
    try:
        payload = json.loads(body_text)
    except json.JSONDecodeError:
        return json_response(
            400,
            "Bad Request",
            {"error": {"code": "invalid_json", "message": "Request body must be JSON."}},
        )

    if not isinstance(payload, dict):
        return json_response(
            400,
            "Bad Request",
            {"error": {"code": "invalid_body", "message": "JSON body must be an object."}},
        )

    try:
        task = create_task_service(payload)
    except ValueError as error:
        return json_response(
            400,
            "Bad Request",
            {"error": {"code": "validation_error", "message": str(error)}},
        )

    return json_response(201, "Created", {"data": task})


def app(environ: dict[str, object], start_response: Callable[..., object]) -> list[bytes]:
    setup_testing_defaults(environ)
    method = str(environ["REQUEST_METHOD"])
    path = str(environ["PATH_INFO"])

    if method == "POST" and path == "/tasks":
        body = str(environ.get("wsgi.input_text", ""))
        response = handle_create_task(body)
    else:
        response = json_response(
            404,
            "Not Found",
            {"error": {"code": "not_found", "message": "Route not found."}},
        )

    start_response(response.status, response.headers)
    return [json.dumps(response.body).encode("utf-8")]
```

The service function does not know about WSGI. That is the point. It can be tested like normal Python.

## ⚠️ Common Mistakes

- Returning different error shapes from different routes.
- Letting JSON parsing errors become stack traces.
- Passing raw request dictionaries deep into business logic.
- Logging request bodies that may contain private data.
- Returning `200 OK` for failed validation.
- Treating `wsgiref.simple_server` as production hosting.

## 💡 Reminder

A route should translate, not dominate. Keep the app's real behavior in testable service functions.

## 🧼 Clean-Code Lens

- Use response helper functions for consistent JSON.
- Use explicit status codes.
- Map known exceptions to public messages.
- Keep internal details in logs, not response bodies.
- Validate body shape before reading fields.
- Keep production framework migration easy by avoiding framework-shaped business logic.

## 🧪 Practice Tasks

1. Choose two routes for your capstone.
2. Write the request and response shape for each route.
3. Create one service function that accepts normal Python values, not an HTTP request object.
4. Add a validation error response with a stable error code.
5. Write one test that calls the service function directly.
6. Write one test that checks the HTTP response shape.

## ✅ Knowledge Check

1. Why should a service function avoid depending on raw HTTP objects?
2. What belongs in a consistent JSON error response?
3. Why is `wsgiref` useful for learning but not production hosting?
4. Why should validation failures avoid `200 OK`?
5. What private information should not be logged from request bodies?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: direct tests, portability, simpler logic
  CONSIDER: code, public message, stable shape
  CONSIDER: reference implementation, basic server, production limits
  CONSIDER: client behavior, API contract, correctness
  WATCH: secrets, notes, passwords, tokens, personal data
END
```

## 🔗 Resources

- [Official Python documentation: wsgiref](https://docs.python.org/3.14/library/wsgiref.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python documentation: http.HTTPStatus](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [PEP 3333: Python Web Server Gateway Interface v1.0.1](https://peps.python.org/pep-3333/)

## 🧭 Takeaways

- HTTP handlers should be thin translators.
- Service functions are where workflows become testable.
- Public errors should be consistent, useful, and safe.

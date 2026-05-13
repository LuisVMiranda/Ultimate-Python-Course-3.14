# Minimal Web App Architecture

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the parts of a small Python web app in everyday language.
- Separate server glue, routing, handlers, storage, and rendering.
- Identify why `http.server` is useful for learning but not production.
- Sketch a project layout that can grow without becoming tangled.

## 🧠 Layman Explanation

A web app is like a small office. The front desk receives visitors, checks what they need, sends them to the right worker, and gives the answer back. In a Python web app, the server receives the request, the router decides which handler should work on it, the handler performs the task, and the response is sent back to the browser.

> Key mental model: the server should receive traffic, but your application code should decide what the traffic means.

## 🌍 Why This Matters

Real backend work is mostly boundary management. The browser speaks HTTP. Your app speaks Python. A database speaks storage rules. A template speaks user interface. If every concern is mixed into one large file, even a simple change becomes risky.

This month keeps the tools small so you can see the shape underneath frameworks like Flask, Django, FastAPI, Starlette, and Litestar. Later frameworks automate much of this wiring, but they do not remove the need to understand it.

## 📚 Concept Walkthrough

| Part | Plain Meaning | Professional Habit |
|---|---|---|
| Server adapter | Receives HTTP bytes and sends HTTP bytes | Keep it thin and replaceable. |
| Request model | A Python object that describes method, path, query, and body | Normalize input once at the boundary. |
| Router | Chooses which handler matches a request | Keep route rules explicit and easy to scan. |
| Handler | Function that performs one web action | Keep business behavior small and testable. |
| Storage | Functions or classes that read and write app data | Hide file or database details behind a boundary. |
| Renderer | Turns app data into HTML or JSON | Escape untrusted text before output. |

## 💻 Code Example

This tiny layout is not a full app yet. It shows how the pieces can talk without everything depending on the server class.

```python
from dataclasses import dataclass
from http import HTTPStatus


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    query: dict[str, list[str]]
    body: str = ""


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: str


def home_page(request: Request) -> Response:
    return Response(
        status=HTTPStatus.OK,
        content_type="text/html; charset=utf-8",
        body="<h1>Personal Notes</h1>",
    )


def not_found(request: Request) -> Response:
    return Response(
        status=HTTPStatus.NOT_FOUND,
        content_type="text/plain; charset=utf-8",
        body=f"No route for {request.method} {request.path}",
    )


def route(request: Request) -> Response:
    if request.method == "GET" and request.path == "/":
        return home_page(request)
    return not_found(request)


sample = Request(method="GET", path="/", query={})
response = route(sample)
print(response.status, response.body)
```

The important detail is not the number of files. The important detail is direction: the server can call the application, but the application does not need to know every server detail.

## ⚠️ Common Mistakes

- Putting route matching, file saving, HTML rendering, and server startup into one giant method.
- Treating `http.server` as production infrastructure. The official documentation warns that it only implements basic security checks.
- Letting handlers read raw server fields directly instead of receiving a normalized request object.
- Returning plain strings everywhere without status codes or content types.
- Skipping small tests because the app "works in the browser."

## 💡 Reminder

Make the boundary boring: receive a request, choose a handler, return a response.

## 🧼 Clean-Code Lens

- Keep server startup code in one place.
- Keep route matching data-driven or at least easy to scan.
- Make handlers normal Python functions when possible.
- Use explicit `HTTPStatus` values instead of magic numbers.
- Keep browser-facing output separate from storage logic.

## 🧪 Practice Tasks

1. Draw a request flow for `GET /notes`.
2. Add a `health_check()` handler that returns plain text.
3. Explain why a handler should not open the server socket itself.
4. List three app parts you would test without a browser.

## ✅ Knowledge Check

1. What is the difference between a server adapter and a handler?
2. Why is `http.server` acceptable for learning but not for production use?
3. In the code example, where would you add a route for `GET /notes`?
4. Why does a `Response` object need a status code and content type?
5. What risk appears when user text is rendered directly into HTML?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  COMPARE: HTTP boundary, application behavior
END

QUESTION 2
BEGIN
  CONSIDER: official warning, basic security checks, local learning
END

QUESTION 3
BEGIN
  LOOK_AT: route function, method check, path check
END

QUESTION 4
BEGIN
  CONSIDER: browser interpretation, error handling, protocol clarity
END

QUESTION 5
BEGIN
  WATCH: HTML injection, XSS foundation, escaping
END
```

## 🔗 Resources

- [Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A web app is easier to understand when the server, router, handlers, storage, and renderer have separate jobs.
- `http.server` is a teaching tool here, not a deployment recommendation.
- Professional architecture starts with small boundaries, not large frameworks.


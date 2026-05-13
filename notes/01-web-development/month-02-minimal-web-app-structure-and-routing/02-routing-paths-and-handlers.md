# Routing Paths And Handlers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain routing as method-and-path matching.
- Build a tiny router using regular Python data structures.
- Return `404 Not Found` and `405 Method Not Allowed` intentionally.
- Keep handler functions focused on one web action.

## 🧠 Layman Explanation

Routing is the app's address book. If someone asks for `/notes`, the app sends the request to the notes-list handler. If someone asks for `/about`, the app sends the request to the about-page handler. If the address is not in the book, the app should say so clearly.

> Key mental model: routing is not business logic; routing is how the request finds the business logic.

## 🌍 Why This Matters

Backend developers spend a lot of time reading routes. In a real codebase, routes tell you what the application can do. Clear routing makes onboarding, debugging, testing, security review, and documentation easier.

This is also where many security mistakes begin. If a route accepts a method it should not accept, a browser or script may trigger behavior accidentally. If a path is parsed loosely, users may reach resources they should not reach.

## 📚 Concept Walkthrough

| Concept | Meaning | Example |
|---|---|---|
| Method | The action style requested by the client | `GET`, `POST` |
| Path | The resource location inside the site | `/notes`, `/notes/new` |
| Handler | Function called for a matched route | `list_notes()` |
| 404 | The path does not exist | `GET /missing` |
| 405 | The path exists, but the method is not allowed | `POST /notes/123` when only `GET` is supported |

## 💻 Code Example

This router is deliberately small. It can match exact routes and produce different errors for unknown paths versus unsupported methods.

```python
from collections.abc import Callable
from dataclasses import dataclass
from http import HTTPStatus


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    query: dict[str, list[str]]


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: str


Handler = Callable[[Request], Response]


def list_notes(request: Request) -> Response:
    return Response(HTTPStatus.OK, "text/plain; charset=utf-8", "Notes list")


def new_note_form(request: Request) -> Response:
    return Response(HTTPStatus.OK, "text/plain; charset=utf-8", "New note form")


ROUTES: dict[tuple[str, str], Handler] = {
    ("GET", "/notes"): list_notes,
    ("GET", "/notes/new"): new_note_form,
}


def path_exists(path: str) -> bool:
    return any(route_path == path for _method, route_path in ROUTES)


def route(request: Request) -> Response:
    handler = ROUTES.get((request.method, request.path))
    if handler is not None:
        return handler(request)

    if path_exists(request.path):
        return Response(
            HTTPStatus.METHOD_NOT_ALLOWED,
            "text/plain; charset=utf-8",
            f"{request.method} is not allowed for {request.path}",
        )

    return Response(
        HTTPStatus.NOT_FOUND,
        "text/plain; charset=utf-8",
        f"No route for {request.path}",
    )


print(route(Request("GET", "/notes", {})).status)
print(route(Request("POST", "/notes", {})).status)
```

## ⚠️ Common Mistakes

- Checking only the path and forgetting the HTTP method.
- Returning `404` for every problem, even when the path exists but the method is wrong.
- Letting route handlers mutate global app state directly.
- Creating route patterns so clever that beginners cannot predict which handler will run.
- Building dynamic paths before validating what path shapes the app actually supports.

## 💡 Reminder

A clear route table is a map of your application. Keep it readable.

## 🧼 Clean-Code Lens

- Use tuples like `(method, path)` for exact routes while learning.
- Normalize methods to uppercase at the request boundary.
- Keep route lookup separate from handler behavior.
- Prefer explicit error responses over silent fallbacks.
- Add dynamic path parsing only when the app truly needs it.

## 🧪 Practice Tasks

1. Add a `GET /health` route that returns `OK`.
2. Add a `GET /about` route that returns one sentence about the app.
3. Change the router so unsupported methods say which path was affected.
4. Write three example requests and predict their status codes.

## ✅ Knowledge Check

1. Why should a route key include both method and path?
2. What is the difference between `404 Not Found` and `405 Method Not Allowed`?
3. Why should routing stay separate from storage behavior?
4. What does `ROUTES.get((request.method, request.path))` return when no route exists?
5. What would make this exact-match router insufficient for a larger app?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: same path, different actions, safety
END

QUESTION 2
BEGIN
  COMPARE: unknown path, known path with wrong method
END

QUESTION 3
BEGIN
  CONSIDER: testability, single responsibility, review
END

QUESTION 4
BEGIN
  LOOK_AT: dict get, None, fallback branch
END

QUESTION 5
BEGIN
  WATCH: dynamic IDs, path parameters, nested resources
END
```

## 🔗 Resources

- [Python 3.14 `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [Python 3.14 `collections.abc` documentation](https://docs.python.org/3.14/library/collections.abc.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)

## 🧭 Takeaways

- Routing chooses a handler; it should not perform the whole app workflow.
- Method-aware routing prevents accidental or unclear behavior.
- Good error responses make local debugging and future API behavior easier.


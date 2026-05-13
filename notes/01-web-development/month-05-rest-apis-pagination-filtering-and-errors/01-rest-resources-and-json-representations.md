# REST Resources and JSON Representations

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain REST in plain language without treating it as magic.
- Distinguish resources, routes, methods, and representations.
- Use Python data classes and `json` to build API-shaped response bodies.
- Choose basic status codes for common API outcomes.
- Avoid leaking private fields in public JSON responses.

## 🧠 Layman Explanation

A REST API is like a front desk for organized records. The client asks for a thing by name, such as "notes" or "note 42". The server decides what that thing means, performs the allowed action, and returns a clear document the client can understand.

> Key mental model: a resource is the thing being talked about; JSON is only one way to describe that thing.

REST stands for Representational State Transfer. In beginner terms, this means clients do not receive your Python objects directly. They receive a representation: usually a JSON document that describes the current state of a resource.

## 🌍 Why This Matters

Real backend jobs often involve APIs before they involve advanced frameworks. Mobile apps, dashboards, browser frontends, partners, automation scripts, and internal tools all need predictable JSON endpoints.

If an API is vague, every client has to guess. If it leaks internal fields, it can expose private data. If it uses random status codes, client-side error handling becomes fragile. A professional API is not just code that "returns data"; it is a contract.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Resource | A thing the API exposes | `/notes`, `/notes/{id}`, `/tags` |
| Route | The URL pattern used to reach a resource | `GET /notes` |
| Method | The action the client is asking for | `GET`, `POST`, `PUT`, `DELETE` |
| Representation | The response format for the resource | JSON object or list |
| Status code | A short outcome signal | `200 OK`, `201 Created`, `404 Not Found` |

Good REST design usually starts with nouns, not verbs. Prefer `/notes` over `/get_notes`. The HTTP method already tells the action.

| Client Wants To | Method | Route | Typical Status |
|---|---|---|---|
| List notes | `GET` | `/notes` | `200 OK` |
| Create note | `POST` | `/notes` | `201 Created` |
| Read one note | `GET` | `/notes/{id}` | `200 OK` or `404 Not Found` |
| Replace one note | `PUT` | `/notes/{id}` | `200 OK` |
| Delete one note | `DELETE` | `/notes/{id}` | `204 No Content` |

## 💻 Code Example

This example does not start a server yet. It focuses on the shape of an API response.

```python
from dataclasses import dataclass
from datetime import UTC, datetime
from http import HTTPStatus
import json


@dataclass(frozen=True)
class Note:
    id: int
    title: str
    body: str
    tag: str
    created_at: datetime
    internal_review_flag: bool = False


def serialize_note(note: Note) -> dict[str, object]:
    return {
        "id": note.id,
        "title": note.title,
        "body": note.body,
        "tag": note.tag,
        "created_at": note.created_at.isoformat(),
    }


def json_response(status: HTTPStatus, payload: dict[str, object]) -> tuple[int, str]:
    return status.value, json.dumps(payload, indent=2, sort_keys=True)


def show_note(note: Note | None) -> tuple[int, str]:
    if note is None:
        return json_response(
            HTTPStatus.NOT_FOUND,
            {"error": {"code": "not_found", "message": "Note was not found."}},
        )

    return json_response(HTTPStatus.OK, {"data": serialize_note(note)})


sample_note = Note(
    id=1,
    title="Prepare API portfolio notes",
    body="Draft endpoints and test error cases.",
    tag="career",
    created_at=datetime.now(UTC),
    internal_review_flag=True,
)

status_code, body = show_note(sample_note)
print(status_code)
print(body)
```

Notice that `internal_review_flag` is not serialized. Public API responses should be intentionally shaped, not dumped from internal objects.

## ⚠️ Common Mistakes

- Treating every endpoint as a verb, such as `/create_note` and `/delete_note`.
- Returning raw Python objects instead of controlled JSON dictionaries.
- Mixing private storage fields into public response bodies.
- Using `200 OK` for every result, including validation errors and missing resources.
- Designing routes around current database tables instead of client-facing concepts.

## 💡 Reminder

Design the public contract first, then make your Python code support that contract.

## 🧼 Clean-Code Lens

- Keep serialization in a small function such as `serialize_note`.
- Use `http.HTTPStatus` instead of unexplained magic numbers.
- Return one consistent top-level shape, such as `{"data": ...}` for success.
- Keep private fields private unless there is a deliberate reason to expose them.
- Separate response building from database access.

## 🧪 Practice Tasks

1. Design resource routes for a simple bookmarks API.
2. Write a `serialize_bookmark()` function that hides an internal `source_ip` field.
3. Choose status codes for create, missing item, validation failure, and delete success.
4. Rewrite three verb-style routes into noun-style REST routes.
5. Add a `meta` object to a list response that includes `count`.

## ✅ Knowledge Check

1. What is the difference between a resource and a JSON representation?
2. Why is `/notes` usually better than `/get_notes`?
3. Why should an API avoid dumping an entire data class directly to JSON?
4. Which status code category usually means the client sent a bad request?
5. What should a client be able to infer from `201 Created`?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: noun resources, methods as actions, status categories
  WATCH: private fields, raw object dumps, inconsistent response shape
END

KNOWLEDGE CHECK
BEGIN
  CONSIDER: resource, representation, HTTP method, 4xx, creation success
END
```

## 🔗 Resources

- [Official Python `http` documentation](https://docs.python.org/3.14/library/http.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [MDN HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP)

## 🧭 Takeaways

- REST APIs expose resources through routes and methods.
- JSON is a representation, not your internal Python object.
- Public response shapes should be deliberate, stable, and privacy-aware.
- Status codes are part of the API contract.

# Personal Notes Web App Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small local web app with clear boundaries.
- Combine routing, handlers, storage, rendering, and tests.
- Apply safe input handling to note titles and bodies.
- Describe what would need to change before production deployment.

## 🧠 Layman Explanation

The capstone is a tiny notebook served through a browser. The browser asks for pages, the Python app routes the request, handlers work with notes, the renderer creates safe HTML, and storage saves the notes locally.

> Key mental model: build the smallest complete system that still respects professional boundaries.

## 🌍 Why This Matters

Small web apps teach the same shape as larger systems: routes, validation, persistence, output rendering, error handling, and tests. A personal notes app is simple enough to finish, but realistic enough to reveal important backend habits.

This project is local-only. It does not include authentication, CSRF protection, production hosting, database migrations, or multi-user permissions yet. Those concerns appear in later months. For now, the goal is clean structure.

## 📚 Capstone Requirements

| Feature | Minimum Behavior | Quality Expectation |
|---|---|---|
| Home page | Links to notes list and new-note page | Clear navigation. |
| Notes list | Shows saved notes | Escapes titles and bodies. |
| New note page | Shows a simple form | Explains required fields. |
| Create note | Accepts title and body | Rejects blank titles and oversized input. |
| Storage | Saves local JSON | Keeps file handling isolated. |
| Tests | Covers routing and validation | Uses temporary storage. |

## 💻 Project Skeleton

Use readable filenames and keep the app standard-library-first.

```text
personal_notes/
  app.py
  models.py
  rendering.py
  routing.py
  storage.py
  server.py
  tests/
    test_routing.py
    test_handlers.py
```

The exact folder name is flexible. The boundaries are not.

## 💻 Code Example

This is a small integration sketch. It is not the entire capstone solution; it shows the app contract that your files should share.

```python
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path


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
    headers: dict[str, str]


def redirect(location: str) -> Response:
    return Response(
        status=HTTPStatus.SEE_OTHER,
        content_type="text/plain; charset=utf-8",
        body="Redirecting",
        headers={"Location": location},
    )


def validate_title(title: str) -> list[str]:
    errors: list[str] = []
    if not title.strip():
        errors.append("Title is required.")
    if len(title) > 80:
        errors.append("Title must be 80 characters or fewer.")
    return errors


def choose_storage_path(app_directory: Path) -> Path:
    data_directory = app_directory / "data"
    data_directory.mkdir(exist_ok=True)
    return data_directory / "notes.json"


print(redirect("/notes").status)
print(validate_title("  "))
```

When you finish the capstone, the server adapter should be the only part that imports `http.server`. Most tests should target routing, handlers, storage, and rendering directly.

## ⚠️ Common Mistakes

- Building one huge `server.py` file that owns every detail.
- Saving note data before validation succeeds.
- Rendering note text without escaping it.
- Using production language for a local learning server.
- Testing only the final browser screen and ignoring route or storage behavior.

## 💡 Reminder

The capstone is complete when the boundaries are clean, not when the file count is large.

## 🧼 Clean-Code Lens

- Keep the note model small: title, body, created date if you need it.
- Validate input before storage.
- Store local JSON through a small storage module.
- Render user values through escaping helpers.
- Use tests to prove the app rejects bad input and preserves good input.
- Document that `http.server` is local development infrastructure only.

## 🧪 Practice Tasks

1. Create the project skeleton and add empty modules.
2. Implement a route table for `GET /`, `GET /notes`, `GET /notes/new`, and `POST /notes`.
3. Implement JSON storage with `load_notes()` and `save_notes()`.
4. Render the notes list with escaped note text.
5. Write tests for missing routes, blank titles, and successful note creation.

## ✅ Knowledge Check

1. Which module should import `http.server`, and why?
2. Why should note validation happen before storage?
3. What test proves the app does not save a blank title?
4. What security problem does HTML escaping reduce?
5. Name two features this local capstone does not yet include for production use.

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CREATE: app modules, tests folder, no tutorial files outside notes
END

TASK 2
BEGIN
  MAP: method plus path, handler, 404, 405
END

TASK 3
BEGIN
  CONSIDER: pathlib, json, missing file, encoding
END

TASK 4
BEGIN
  WATCH: html.escape, title, body, empty list
END

TASK 5
BEGIN
  TEST: status codes, temporary storage, saved records
END
```

## 🔗 Resources

- [Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A small web app can still model professional backend boundaries.
- Local JSON storage is acceptable for this learning capstone, but it is not the final production architecture.
- Month 03 can build on this foundation with forms, validation depth, templates, and sessions.


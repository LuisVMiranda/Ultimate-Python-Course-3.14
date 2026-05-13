# Job Application Tracker Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small form-based web app with professional boundaries.
- Combine parsing, validation, rendering, storage, sessions, and tests.
- Build a local job application tracker that rejects unsafe or incomplete submissions.
- Explain what must change before this project becomes production-ready.

## 🧠 Layman Explanation

The capstone is a simple dashboard for tracking job applications. The user fills out a form, Python checks the data, accepted records are stored, and the browser receives a safe page or a redirect with a one-time confirmation message.

> Key mental model: a good web app protects the path from request to stored record.

## 🌍 Why This Matters

This project is practical for learners entering the job market, and it teaches real backend habits at the same time. A job tracker needs useful fields, clear errors, safe rendering, and tests. Those are the same skills used in support-ticket systems, CRM tools, applicant tracking systems, and internal dashboards.

The project is local-only. It does not include real authentication, a database, HTTPS deployment, CSRF protection, or multi-user permissions yet. Later Web Development months will add those concerns.

## 📚 Capstone Requirements

| Feature | Minimum Behavior | Quality Expectation |
|---|---|---|
| Application list | Shows company, role, status, and link | Escapes all user-controlled text. |
| New application form | Shows fields for company, role, status, URL, notes | Preserves safe values after validation errors. |
| Create application | Accepts `POST /applications` | Parses first, validates second, stores last. |
| Validation | Rejects blank company/role, invalid status, bad URL, oversized notes | Returns field-specific messages. |
| Flash message | Shows "Application saved." after redirect | Uses a signed random session ID. |
| Storage | Saves local JSON | Keeps file I/O behind storage functions. |
| Tests | Covers parser, validation, rendering, sessions, and handler workflow | Avoids depending only on browser clicks. |

## 💻 Project Skeleton

Use a clear folder structure. The exact package name can vary, but the responsibilities should stay separate.

```text
job_tracker/
  app.py
  forms.py
  models.py
  rendering.py
  routing.py
  sessions.py
  storage.py
  server.py
  tests/
    test_forms.py
    test_rendering.py
    test_sessions.py
    test_handlers.py
```

## 💻 Code Example

This integration sketch shows the handler shape. It is not the full solution; it shows how the boundaries should cooperate.

```python
from dataclasses import dataclass
from http import HTTPStatus


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: str
    headers: dict[str, str]


@dataclass(frozen=True)
class Application:
    company: str
    role: str
    status: str
    posting_url: str
    notes: str


class ApplicationStorage:
    def __init__(self) -> None:
        self._items: list[Application] = []

    def add(self, application: Application) -> None:
        self._items.append(application)

    def list_all(self) -> list[Application]:
        return list(self._items)


def redirect(location: str, headers: dict[str, str] | None = None) -> Response:
    response_headers = {"Location": location}
    if headers:
        response_headers.update(headers)
    return Response(
        status=HTTPStatus.SEE_OTHER,
        content_type="text/plain; charset=utf-8",
        body="Redirecting",
        headers=response_headers,
    )


def create_application_handler(
    fields: dict[str, str],
    storage: ApplicationStorage,
) -> Response:
    company = fields.get("company", "").strip()
    role = fields.get("role", "").strip()
    status = fields.get("status", "").strip()

    errors: dict[str, str] = {}
    if not company:
        errors["company"] = "Company is required."
    if not role:
        errors["role"] = "Role is required."
    if status not in {"applied", "interview", "offer", "rejected"}:
        errors["status"] = "Choose a known status."

    if errors:
        return Response(
            status=HTTPStatus.BAD_REQUEST,
            content_type="text/html; charset=utf-8",
            body="Render the form again with escaped errors.",
            headers={},
        )

    storage.add(
        Application(
            company=company,
            role=role,
            status=status,
            posting_url=fields.get("posting_url", "").strip(),
            notes=fields.get("notes", "").strip(),
        )
    )
    return redirect("/applications")


storage = ApplicationStorage()
response = create_application_handler(
    {"company": "Northwind", "role": "Backend Developer", "status": "applied"},
    storage,
)
print(response.status)
print(storage.list_all())
```

The complete capstone should call your real parser, validator, renderer, session store, and JSON storage. This sketch stays short so the flow is visible.

## ⚠️ Common Mistakes

- Saving the application before checking all fields.
- Rendering company, role, notes, or error text without escaping.
- Storing session data directly in the cookie.
- Letting the handler know too much about JSON file details.
- Treating a local learning app as a deployed production system.
- Skipping tests for rejected submissions.

## 💡 Reminder

The capstone is successful when every boundary has one job and every risky input path has a test.

## 🧼 Clean-Code Lens

- Keep form parsing in `forms.py`.
- Keep validation in pure functions that return commands or errors.
- Keep storage behind `load_applications()` and `save_applications()` or a small storage class.
- Keep HTML escaping inside `rendering.py`.
- Keep session signing and flash-message behavior inside `sessions.py`.
- Keep `http.server` adapter code inside `server.py`.

## 🧪 Practice Tasks

1. Build the project skeleton and add empty modules.
2. Implement form parsing with body-size and field-count limits.
3. Implement validation for company, role, status, posting URL, and notes.
4. Render the list page, new form page, and validation-error page safely.
5. Add session signing and a one-time flash message after successful creation.
6. Write tests for invalid form data, valid creation, escaped rendering, and tampered cookie verification.

## ✅ Knowledge Check

1. Why should `server.py` be a thin adapter?
2. Which step should happen first: storage or validation?
3. What data should the cookie carry in this capstone?
4. What test proves the app does not render raw user HTML?
5. Name three production concerns this local capstone intentionally postpones.

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: framework boundary, testability, isolate http.server
END

QUESTION 2
BEGIN
  ORDER: parse, validate, store, redirect
END

QUESTION 3
BEGIN
  USE: signed random session identifier only
END

QUESTION 4
BEGIN
  TEST: input with angle brackets, escaped output, no raw script tag
END

QUESTION 5
BEGIN
  EXAMPLES: authentication, CSRF, HTTPS, database, deployment, permissions
END
```

## 🔗 Resources

- [Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `http.cookies` documentation](https://docs.python.org/3.14/library/http.cookies.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Form workflows are a chain of boundaries.
- Validation must happen before storage.
- Templates must escape user-controlled values.
- Cookies should carry minimal, signed references.
- Tests should cover both accepted and rejected submissions.

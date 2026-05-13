# Private Dashboard Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine password hashing, login, signed sessions, authorization, ownership checks, and CSRF tokens.
- Design a private dashboard boundary that keeps user notes separated.
- Write tests for successful and denied authentication workflows.
- Explain the production gaps that remain after a local learning capstone.
- Present the project as portfolio evidence without overstating its security level.

## 🧠 Layman Explanation

The capstone is a small locked notebook. A visitor can create an account, log in, see only their own notes, create a new note through a real form, and log out. The notebook checks the badge at the door, checks the locker number before showing a note, and checks a form token before changing anything.

> Key mental model: a private dashboard is a chain of checks; one missing link can expose private data.

This capstone is still standard-library-first. It teaches the shape of the system before a framework takes over the plumbing.

## 🌍 Why This Matters

Authenticated dashboards are everywhere: support portals, admin tools, school systems, banking interfaces, applicant trackers, medical portals, and SaaS products. The job-market value is not that you wrote your own production authentication library. It is that you can explain the security boundaries that real frameworks enforce.

In a portfolio, this capstone should be described honestly: "local educational authentication flow with tests" rather than "production-secure login system."

## 📚 Concept Walkthrough

| Module | Responsibility |
|---|---|
| `passwords.py` | Hash and verify passwords. |
| `sessions.py` | Create, sign, verify, expire, and delete sessions. |
| `csrf.py` | Generate and verify form tokens. |
| `accounts.py` | Register and look up users. |
| `notes.py` | Read and write user-owned notes. |
| `handlers.py` | Coordinate request data, guards, services, and responses. |
| `tests/` | Prove allowed and denied paths. |

| Workflow | Required Checks |
|---|---|
| Register | Validate email/password, hash password, create account. |
| Login | Generic failure, verify password, create session cookie. |
| Dashboard | Verify session, load only current user's notes. |
| Create note | Verify session, verify CSRF, validate title/body, save owner ID. |
| View note | Verify session, check ownership or return not found. |
| Logout | Verify CSRF, delete session, clear cookie. |

## 💻 Code Example

This compact core shows the capstone boundaries in one file. A finished project should split the pieces into modules after the learner understands the flow.

```python
from dataclasses import dataclass, field
from hashlib import pbkdf2_hmac
from http import HTTPStatus
import hmac
import secrets


ITERATIONS = 260_000


@dataclass(frozen=True)
class PasswordRecord:
    salt_hex: str
    hash_hex: str
    iterations: int = ITERATIONS


@dataclass(frozen=True)
class Account:
    user_id: int
    email: str
    password_record: PasswordRecord


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    title: str
    body: str


@dataclass
class AppState:
    accounts_by_email: dict[str, Account] = field(default_factory=dict)
    sessions: dict[str, int] = field(default_factory=dict)
    csrf_by_session: dict[str, str] = field(default_factory=dict)
    notes: dict[int, Note] = field(default_factory=dict)
    next_user_id: int = 1
    next_note_id: int = 1


def hash_password(password: str) -> PasswordRecord:
    if len(password) < 12:
        raise ValueError("Password must be at least 12 characters.")
    salt = secrets.token_bytes(16)
    password_hash = pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return PasswordRecord(salt_hex=salt.hex(), hash_hex=password_hash.hex())


def verify_password(password: str, record: PasswordRecord) -> bool:
    salt = bytes.fromhex(record.salt_hex)
    expected = bytes.fromhex(record.hash_hex)
    actual = pbkdf2_hmac("sha256", password.encode("utf-8"), salt, record.iterations)
    return hmac.compare_digest(actual, expected)


def register(state: AppState, email: str, password: str) -> tuple[HTTPStatus, str]:
    normalized_email = email.strip().lower()
    if "@" not in normalized_email:
        return HTTPStatus.UNPROCESSABLE_CONTENT, "Email is invalid."
    if normalized_email in state.accounts_by_email:
        return HTTPStatus.CONFLICT, "Account already exists."

    account = Account(
        user_id=state.next_user_id,
        email=normalized_email,
        password_record=hash_password(password),
    )
    state.accounts_by_email[normalized_email] = account
    state.next_user_id += 1
    return HTTPStatus.CREATED, "Account created."


def login(state: AppState, email: str, password: str) -> tuple[HTTPStatus, str]:
    account = state.accounts_by_email.get(email.strip().lower())
    if account is None or not verify_password(password, account.password_record):
        return HTTPStatus.UNAUTHORIZED, "Invalid email or password."

    session_id = secrets.token_urlsafe(32)
    state.sessions[session_id] = account.user_id
    state.csrf_by_session[session_id] = secrets.token_urlsafe(32)
    return HTTPStatus.OK, session_id


def current_user_id(state: AppState, session_id: str | None) -> int | None:
    if session_id is None:
        return None
    return state.sessions.get(session_id)


def create_note(
    state: AppState,
    session_id: str | None,
    csrf_token: str | None,
    title: str,
    body: str,
) -> tuple[HTTPStatus, str]:
    user_id = current_user_id(state, session_id)
    if user_id is None:
        return HTTPStatus.UNAUTHORIZED, "Please log in."

    expected_token = state.csrf_by_session.get(session_id or "")
    if expected_token is None or csrf_token is None:
        return HTTPStatus.FORBIDDEN, "Form expired. Please try again."
    if not hmac.compare_digest(csrf_token, expected_token):
        return HTTPStatus.FORBIDDEN, "Form expired. Please try again."

    clean_title = title.strip()
    clean_body = body.strip()
    if not clean_title or not clean_body:
        return HTTPStatus.UNPROCESSABLE_CONTENT, "Title and body are required."

    note = Note(state.next_note_id, user_id, clean_title, clean_body)
    state.notes[note.note_id] = note
    state.next_note_id += 1
    return HTTPStatus.CREATED, "Note created."


def view_note(state: AppState, session_id: str | None, note_id: int) -> tuple[HTTPStatus, str]:
    user_id = current_user_id(state, session_id)
    if user_id is None:
        return HTTPStatus.UNAUTHORIZED, "Please log in."

    note = state.notes.get(note_id)
    if note is None or note.owner_id != user_id:
        return HTTPStatus.NOT_FOUND, "Note was not found."

    return HTTPStatus.OK, f"{note.title}\n{note.body}"


def logout(state: AppState, session_id: str | None) -> tuple[HTTPStatus, str]:
    if session_id is not None:
        state.sessions.pop(session_id, None)
        state.csrf_by_session.pop(session_id, None)
    return HTTPStatus.OK, "Logged out."
```

The password helper uses the algorithm name `"sha256"` through `pbkdf2_hmac()`. Keeping the algorithm name near the password record makes future migration easier to discuss.

## 🧪 Test Examples

```python
import unittest


class PrivateDashboardTests(unittest.TestCase):
    def test_login_create_and_view_own_note(self) -> None:
        state = AppState()
        register(state, "ada@example.com", "correct horse battery staple")
        status, session_id = login(state, "ada@example.com", "correct horse battery staple")
        self.assertEqual(status, HTTPStatus.OK)

        token = state.csrf_by_session[session_id]
        create_status, _ = create_note(state, session_id, token, "Plan", "Ship the dashboard.")
        self.assertEqual(create_status, HTTPStatus.CREATED)

        view_status, body = view_note(state, session_id, 1)
        self.assertEqual(view_status, HTTPStatus.OK)
        self.assertIn("Ship the dashboard.", body)

    def test_wrong_user_cannot_view_note(self) -> None:
        state = AppState()
        register(state, "ada@example.com", "correct horse battery staple")
        register(state, "grace@example.com", "another correct horse value")
        _, ada_session = login(state, "ada@example.com", "correct horse battery staple")
        _, grace_session = login(state, "grace@example.com", "another correct horse value")

        token = state.csrf_by_session[ada_session]
        create_note(state, ada_session, token, "Private", "Ada only.")

        view_status, _ = view_note(state, grace_session, 1)
        self.assertEqual(view_status, HTTPStatus.NOT_FOUND)

    def test_missing_csrf_token_is_rejected(self) -> None:
        state = AppState()
        register(state, "ada@example.com", "correct horse battery staple")
        _, session_id = login(state, "ada@example.com", "correct horse battery staple")

        status, _ = create_note(state, session_id, None, "Plan", "Missing token.")
        self.assertEqual(status, HTTPStatus.FORBIDDEN)
```

These tests focus on behavior, not implementation details. A larger project would add cookie parsing, response rendering, and persistence tests.

## ⚠️ Common Mistakes

- Presenting this local helper as production authentication.
- Forgetting CSRF on logout or note creation.
- Checking ownership after rendering the note.
- Allowing a user-submitted `owner_id`.
- Logging passwords, session IDs, CSRF tokens, or full private note bodies.
- Writing only happy-path tests.

## 💡 Reminder

Security-sensitive capstones need denied-path tests. A green happy path is not enough evidence.

## 🧼 Clean-Code Lens

- Split password, session, CSRF, account, note, and handler logic into modules after the prototype.
- Keep state mutation behind functions that validate input first.
- Use generic messages for authentication and CSRF failures.
- Store only owner IDs on records; do not trust owner IDs from forms.
- Document production gaps directly in the README.

## 🧪 Practice Tasks

1. Split the compact core into modules with focused responsibilities.
2. Add signed cookie creation and verification from the previous lesson.
3. Add route handlers for `GET /dashboard`, `POST /notes`, `GET /notes/{id}`, and `POST /logout`.
4. Add tests for wrong password, missing session, wrong owner, invalid CSRF, and logout reuse.
5. Write a README security note explaining what this capstone does and does not protect.

## ✅ Knowledge Check

1. Which checks happen before a private note is created?
2. Why does `view_note()` return `404` when another user asks for Ada's note?
3. Which data values should not be logged?
4. Why should the capstone README avoid claiming production security?
5. Which denied-path tests are most important before calling the capstone complete?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: module split, signed cookie, route handlers, denied-path tests, README warning
  WATCH: owner_id trust, missing CSRF, stale logout session
END

KNOWLEDGE CHECK
BEGIN
  USE: session, CSRF, validation, ownership, private data logging
  ADD: honest portfolio wording, wrong password, missing session, wrong owner
END
```

## 🔗 Resources

- [Official Python `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python `hmac` documentation](https://docs.python.org/3.14/library/hmac.html)
- [Official Python `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)
- [Official Python `http.cookies` documentation](https://docs.python.org/3.14/library/http.cookies.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- A private dashboard combines authentication, sessions, authorization, ownership, and CSRF checks.
- Denied paths are core behavior, not edge cases.
- Standard-library examples are useful for learning boundaries, but mature production auth should use hardened tools.
- Honest documentation is part of professional security practice.

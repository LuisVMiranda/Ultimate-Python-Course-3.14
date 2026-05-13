# Public Notes API Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine routing, JSON serialization, pagination, validation, and errors into one small API design.
- Store public notes behind repository functions instead of mixing SQL into handlers.
- Use UUIDs for public note identifiers without exposing database row assumptions.
- Write a capstone checklist that covers correctness, safety, and client usability.
- Explain what would need to change before this became a production API.

## 🧠 Layman Explanation

The capstone is a small public notebook with a service counter. Clients can ask for notes, create a new note, or ask for one note by ID. The counter only accepts valid forms, returns clear receipts, and never lets customers reach into the filing cabinet directly.

> Key mental model: a capstone API is a contract plus boundaries, not just a server that happens to print JSON.

This project is still standard-library-first. That is intentional. Frameworks are useful, but this month is about understanding what frameworks later help organize.

## 🌍 Why This Matters

A public notes API is a realistic portfolio project because it demonstrates several backend skills at once: REST route design, JSON contracts, validation, pagination, persistence, privacy, and tests. These skills transfer to Flask, Django, FastAPI, Litestar, and many internal web systems.

The professional difference is not the size of the project. It is whether the project has clear boundaries and predictable behavior.

## 📚 Concept Walkthrough

| Component | Responsibility |
|---|---|
| Route dispatcher | Match method and path |
| Handler | Coordinate request, validation, repository, and response |
| Repository | Own SQLite reads and writes |
| Serializer | Shape public JSON |
| Error helper | Return consistent failure payloads |
| Tests | Protect the API contract |

| Endpoint | Behavior |
|---|---|
| `GET /notes` | List public notes with `limit`, `offset`, `tag`, and `sort` |
| `POST /notes` | Create a public note from validated JSON |
| `GET /notes/{public_id}` | Return one public note or `404` |
| `GET /health` | Return a small health payload |

## 💻 Code Example

This is a compact capstone core. A complete project would split these pieces into modules such as `models.py`, `repository.py`, `handlers.py`, and `tests/`.

```python
from dataclasses import dataclass
from datetime import UTC, datetime
from http import HTTPStatus
from urllib.parse import parse_qs, urlparse
import json
import sqlite3
import uuid


ALLOWED_TAGS = {"career", "python", "database", "web"}


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    payload: dict[str, object]

    def to_bytes(self) -> bytes:
        return json.dumps(self.payload, indent=2, sort_keys=True).encode("utf-8")


def error_response(
    status: HTTPStatus,
    code: str,
    message: str,
    details: dict[str, str] | None = None,
) -> Response:
    error: dict[str, object] = {"code": code, "message": message}
    if details:
        error["details"] = details
    return Response(status, {"error": error})


def connect(path: str) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            public_id TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            tag TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_public INTEGER NOT NULL DEFAULT 1
        )
        """
    )
    connection.commit()


def serialize_note(row: sqlite3.Row) -> dict[str, object]:
    return {
        "id": row["public_id"],
        "title": row["title"],
        "body": row["body"],
        "tag": row["tag"],
        "created_at": row["created_at"],
    }


def parse_int_parameter(
    query: dict[str, list[str]],
    name: str,
    default: int,
    minimum: int,
    maximum: int,
) -> int | Response:
    raw_value = query.get(name, [str(default)])[0]
    try:
        value = int(raw_value)
    except ValueError:
        return error_response(
            HTTPStatus.UNPROCESSABLE_CONTENT,
            "invalid_query",
            "Query parameter must be an integer.",
            {name: f"{name} must be a whole number."},
        )
    return min(max(value, minimum), maximum)


def create_note(connection: sqlite3.Connection, payload: dict[str, object]) -> Response:
    title = str(payload.get("title", "")).strip()
    body = str(payload.get("body", "")).strip()
    tag = str(payload.get("tag", "")).strip().lower()
    errors: dict[str, str] = {}

    if not title:
        errors["title"] = "Title is required."
    if len(title) > 80:
        errors["title"] = "Title must be 80 characters or fewer."
    if not body:
        errors["body"] = "Body is required."
    if tag not in ALLOWED_TAGS:
        errors["tag"] = "Tag must be one of the allowed public tags."

    if errors:
        return error_response(
            HTTPStatus.UNPROCESSABLE_CONTENT,
            "validation_error",
            "Request body failed validation.",
            errors,
        )

    public_id = str(uuid.uuid4())
    created_at = datetime.now(UTC).isoformat()
    connection.execute(
        """
        INSERT INTO notes (public_id, title, body, tag, created_at, is_public)
        VALUES (?, ?, ?, ?, ?, 1)
        """,
        (public_id, title, body, tag, created_at),
    )
    connection.commit()

    row = connection.execute(
        "SELECT public_id, title, body, tag, created_at FROM notes WHERE public_id = ?",
        (public_id,),
    ).fetchone()
    return Response(HTTPStatus.CREATED, {"data": serialize_note(row)})


def list_notes(connection: sqlite3.Connection, query: dict[str, list[str]]) -> Response:
    limit = parse_int_parameter(query, "limit", default=10, minimum=1, maximum=50)
    if isinstance(limit, Response):
        return limit
    offset = parse_int_parameter(query, "offset", default=0, minimum=0, maximum=10_000)
    if isinstance(offset, Response):
        return offset
    tag = query.get("tag", [""])[0].strip().lower()
    sort = query.get("sort", ["newest"])[0].strip().lower()

    if tag and tag not in ALLOWED_TAGS:
        return error_response(
            HTTPStatus.UNPROCESSABLE_CONTENT,
            "invalid_filter",
            "Tag filter is not allowed.",
            {"tag": "Choose one of the allowed public tags."},
        )
    if sort not in {"newest", "oldest"}:
        return error_response(
            HTTPStatus.UNPROCESSABLE_CONTENT,
            "invalid_sort",
            "Sort option is not allowed.",
            {"sort": "Use newest or oldest."},
        )

    filters = ["is_public = 1"]
    parameters: list[object] = []
    if tag:
        filters.append("tag = ?")
        parameters.append(tag)

    where_sql = " AND ".join(filters)
    direction = "DESC" if sort == "newest" else "ASC"
    total = connection.execute(
        f"SELECT COUNT(*) FROM notes WHERE {where_sql}",
        parameters,
    ).fetchone()[0]
    rows = connection.execute(
        f"""
        SELECT public_id, title, body, tag, created_at
        FROM notes
        WHERE {where_sql}
        ORDER BY id {direction}
        LIMIT ? OFFSET ?
        """,
        [*parameters, limit, offset],
    ).fetchall()

    return Response(
        HTTPStatus.OK,
        {
            "data": [serialize_note(row) for row in rows],
            "meta": {"limit": limit, "offset": offset, "count": len(rows), "total": total},
        },
    )


def dispatch(connection: sqlite3.Connection, method: str, target: str, body: str = "") -> Response:
    parsed = urlparse(target)
    query = parse_qs(parsed.query, keep_blank_values=True)

    if method == "GET" and parsed.path == "/health":
        return Response(HTTPStatus.OK, {"data": {"status": "ok"}})

    if parsed.path == "/notes" and method == "GET":
        return list_notes(connection, query)

    if parsed.path == "/notes" and method == "POST":
        try:
            payload = json.loads(body)
        except json.JSONDecodeError:
            return error_response(
                HTTPStatus.BAD_REQUEST,
                "invalid_json",
                "Request body must be valid JSON.",
            )
        if not isinstance(payload, dict):
            return error_response(
                HTTPStatus.BAD_REQUEST,
                "invalid_json_object",
                "Request body must be a JSON object.",
            )
        return create_note(connection, payload)

    return error_response(HTTPStatus.NOT_FOUND, "not_found", "Route was not found.")
```

The SQL query uses an allowlisted `direction` value rather than inserting raw query-string text. Values such as `tag`, `limit`, and `offset` are passed as parameters.

## ⚠️ Common Mistakes

- Building SQL from raw query parameter names or sort directions.
- Exposing internal integer IDs when public identifiers would be safer.
- Forgetting to validate JSON shape before using `.get()`.
- Returning private notes from public endpoints.
- Treating standard-library learning code as production-ready without authentication, CSRF protection, rate limits, deployment hardening, backups, and observability.

## 💡 Reminder

A portfolio API should show judgment: small scope, clear contracts, safe boundaries, and tests.

## 🧼 Clean-Code Lens

- Split the final project into modules once the single-file version works.
- Keep repository functions responsible for SQL only.
- Keep handlers responsible for request-to-response coordination.
- Keep serializers responsible for public JSON shape.
- Keep validation strict at the API boundary.
- Use parameterized SQL for values and allowlists for SQL fragments such as sort direction.

## 🧪 Practice Tasks

1. Split the capstone core into `repository.py`, `handlers.py`, and `responses.py`.
2. Add `GET /notes/{public_id}` with a `404` response for missing notes.
3. Add tests for invalid JSON, invalid tag, invalid sort, and private-note exclusion.
4. Add a `links.next` object to list responses.
5. Write a README section that documents all endpoints and example responses.

## ✅ Knowledge Check

1. Why does the capstone use `uuid.uuid4()` for public IDs?
2. Which SQL parts are parameterized, and which are allowlisted?
3. Why should handlers avoid containing raw SQL?
4. What makes this API not production-ready yet?
5. Which tests would best prove the public contract is stable?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: module boundaries, public_id route, error tests, pagination links, endpoint docs
  WATCH: raw SQL fragments, private notes, missing validation, production claims
END

KNOWLEDGE CHECK
BEGIN
  CONSIDER: privacy, parameterized values, allowlisted direction, repository boundary, auth/rate limits
END
```

## 🔗 Resources

- [Official Python `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python `uuid` documentation](https://docs.python.org/3.14/library/uuid.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [OWASP API Security Top 10](https://owasp.org/API-Security/)

## 🧭 Takeaways

- The capstone ties together routing, JSON, validation, pagination, storage, and errors.
- Public API identifiers and internal database IDs are different design choices.
- SQL values should be parameterized; SQL fragments should be allowlisted or avoided.
- A good learning API still needs explicit limits before being described as production-ready.

# Testing API Behavior and Edge Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test API handlers without starting a real HTTP server.
- Cover success responses, validation failures, missing resources, and pagination edges.
- Use `unittest` assertions to check response status and payload shape.
- Keep tests focused on behavior instead of implementation details.
- Identify security and reliability edge cases before clients find them.

## 🧠 Layman Explanation

Testing an API handler is like checking a vending machine with known coins and button presses. You do not need to ship the machine to a store first. You can press the input, inspect the output, and verify that wrong inputs are rejected cleanly.

> Key mental model: API tests should prove the contract, not the private path the code took to produce it.

A handler that accepts a simple request object and returns a response object is easier to test than one that reaches directly into a live socket, a real database, or global state.

## 🌍 Why This Matters

APIs are used by other programs. A small accidental change can break clients even if the server still "runs." Tests protect the contract: status codes, JSON fields, validation messages, and pagination metadata.

Testing also catches security mistakes. For example, a test can prove that private notes are not returned, oversized limits are clamped, and invalid JSON does not crash the handler.

## 📚 Concept Walkthrough

| Test Type | Example Question |
|---|---|
| Success path | Does `GET /notes` return `200` and a `data` list? |
| Validation failure | Does an empty title return a field error? |
| Missing resource | Does `GET /notes/999` return `404`? |
| Pagination edge | Does `limit=999` get clamped? |
| Privacy check | Are private notes excluded from public results? |

Good tests usually inspect stable outputs. They should not depend on the exact internal helper calls unless the helper itself is the unit under test.

## 💻 Code Example

```python
from dataclasses import dataclass
from http import HTTPStatus
import unittest


@dataclass(frozen=True)
class Note:
    id: int
    title: str
    tag: str
    is_public: bool


def list_notes(notes: list[Note], limit: int) -> tuple[HTTPStatus, dict[str, object]]:
    safe_limit = max(1, min(limit, 50))
    visible = [note for note in notes if note.is_public]
    page = visible[:safe_limit]
    return (
        HTTPStatus.OK,
        {
            "data": [{"id": note.id, "title": note.title, "tag": note.tag} for note in page],
            "meta": {"count": len(page), "limit": safe_limit, "total": len(visible)},
        },
    )


def create_note(payload: dict[str, object]) -> tuple[HTTPStatus, dict[str, object]]:
    title = str(payload.get("title", "")).strip()
    body = str(payload.get("body", "")).strip()
    if not title or not body:
        return (
            HTTPStatus.UNPROCESSABLE_CONTENT,
            {
                "error": {
                    "code": "validation_error",
                    "message": "Request body failed validation.",
                    "details": {
                        "title": "Title is required." if not title else "",
                        "body": "Body is required." if not body else "",
                    },
                }
            },
        )
    return HTTPStatus.CREATED, {"data": {"id": 3, "title": title}}


class ApiBehaviorTests(unittest.TestCase):
    def test_list_notes_excludes_private_notes(self) -> None:
        notes = [
            Note(1, "Public API plan", "web", True),
            Note(2, "Private hiring note", "career", False),
        ]

        status, payload = list_notes(notes, limit=10)

        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(payload["meta"]["total"], 1)
        self.assertEqual(payload["data"][0]["title"], "Public API plan")

    def test_list_notes_clamps_large_limit(self) -> None:
        status, payload = list_notes([], limit=999)

        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(payload["meta"]["limit"], 50)

    def test_create_note_rejects_missing_body(self) -> None:
        status, payload = create_note({"title": "Valid title"})

        self.assertEqual(status, HTTPStatus.UNPROCESSABLE_CONTENT)
        self.assertEqual(payload["error"]["code"], "validation_error")
        self.assertIn("body", payload["error"]["details"])


if __name__ == "__main__":
    unittest.main()
```

The tests are small because the functions are small. That is the design lesson.

## ⚠️ Common Mistakes

- Only testing happy paths.
- Testing through a live server when a direct handler test would be simpler.
- Checking exact JSON string formatting instead of parsed payload fields.
- Forgetting privacy cases such as private records in public list endpoints.
- Letting test data hide edge cases by always using perfect inputs.

## 💡 Reminder

For APIs, the contract is the behavior: method, route, status, payload, headers, and safe failure mode.

## 🧼 Clean-Code Lens

- Test response status and payload shape together.
- Use simple in-memory data for handler tests.
- Keep one main behavior per test method.
- Include edge cases for empty input, invalid input, missing IDs, and oversized limits.
- Prefer clear assertions over clever test loops while learning.

## 🧪 Practice Tasks

1. Write a test for `GET /notes/999` returning `404`.
2. Write a test that proves `limit=0` becomes `1` or returns a validation error.
3. Write a test that checks a validation error includes a stable `code`.
4. Add a privacy test for a tag filter.
5. Refactor a handler until it can be tested without a real server.

## ✅ Knowledge Check

1. Why should API tests focus on behavior rather than private implementation steps?
2. What is one privacy edge case for a public notes endpoint?
3. Why is parsed payload testing usually better than string-format testing?
4. What should a validation failure test assert?
5. Why does handler design affect test simplicity?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: status, payload shape, stable code, private records, direct handler call
  WATCH: happy-path-only tests, brittle formatting assertions, live server dependency
END

KNOWLEDGE CHECK
BEGIN
  CONSIDER: contract, privacy, parsed JSON, field details, test seam
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [Python tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Test API contracts directly when possible.
- Include unhappy paths and privacy checks.
- Small handler functions create simple tests.
- Tests should protect client-visible behavior.

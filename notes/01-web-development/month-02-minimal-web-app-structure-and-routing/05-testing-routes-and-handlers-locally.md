# Testing Routes And Handlers Locally

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test router behavior without starting a web server.
- Test handlers using temporary storage paths.
- Explain the difference between unit tests and manual browser checks.
- Catch status-code, validation, and rendering mistakes early.

## 🧠 Layman Explanation

Manual browser testing is like tasting soup at the end. Automated tests are like checking ingredients while you cook. You still need to taste, but you should not wait until the end to discover that the recipe is missing salt.

> Key mental model: most web behavior is normal Python behavior before it becomes browser behavior.

## 🌍 Why This Matters

Professional web teams do not rely only on clicking around. They test routing, validation, permissions, serialization, templates, and database behavior. In this early month, you can already practice that discipline by keeping request and response objects easy to construct in tests.

Local handler tests also make refactoring safer. If the server adapter changes but the app contract stays the same, tests can prove that route behavior still works.

## 📚 Concept Walkthrough

| Test Type | Checks | Example |
|---|---|---|
| Router test | Method and path dispatch | `GET /notes` returns `200`. |
| Handler test | Business behavior | Creating a valid note changes storage. |
| Validation test | Bad input | Blank title returns `400`. |
| Rendering test | Output safety | Raw `<script>` is escaped. |
| Smoke check | App starts locally | Browser can load the home page. |

## 💻 Code Example

This example tests a handler directly. It uses `tempfile.TemporaryDirectory()` so the test does not touch a real notes file.

```python
import json
import tempfile
import unittest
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


def load_notes(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save_notes(path: Path, notes: list[dict[str, str]]) -> None:
    path.write_text(json.dumps(notes, indent=2), encoding="utf-8")


def create_note(request: Request, storage_path: Path) -> Response:
    title = request.body.strip()
    if not title:
        return Response(HTTPStatus.BAD_REQUEST, "text/plain; charset=utf-8", "Title is required")

    notes = load_notes(storage_path)
    notes.append({"title": title})
    save_notes(storage_path, notes)
    return Response(HTTPStatus.SEE_OTHER, "text/plain; charset=utf-8", "Created")


class CreateNoteTests(unittest.TestCase):
    def test_blank_title_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            storage_path = Path(directory) / "notes.json"
            request = Request("POST", "/notes", {}, "   ")

            response = create_note(request, storage_path)

            self.assertEqual(response.status, HTTPStatus.BAD_REQUEST)
            self.assertFalse(storage_path.exists())

    def test_valid_title_is_saved(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            storage_path = Path(directory) / "notes.json"
            request = Request("POST", "/notes", {}, "Study routing")

            response = create_note(request, storage_path)

            self.assertEqual(response.status, HTTPStatus.SEE_OTHER)
            self.assertEqual(load_notes(storage_path), [{"title": "Study routing"}])


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only with a browser and never testing individual handlers.
- Letting tests write to the same file used during manual practice.
- Checking only the response body and ignoring the status code.
- Making handlers depend on global storage paths, which makes tests brittle.
- Skipping unsafe-input tests because the "happy path" works.

## 💡 Reminder

Design handlers so tests can call them like normal Python functions.

## 🧼 Clean-Code Lens

- Inject storage paths or storage objects into handlers.
- Use temporary directories for filesystem tests.
- Assert status codes and side effects.
- Keep one behavior per test when possible.
- Add regression tests before refactoring route or storage code.

## 🧪 Practice Tasks

1. Write a router test for `GET /missing`.
2. Add a test that proves blank note titles are not saved.
3. Add a rendering test that checks escaped `<` appears as `&lt;`.
4. Explain which checks still need a manual browser smoke test.

## ✅ Knowledge Check

1. Why can many web tests run without a live server?
2. What does `TemporaryDirectory()` protect during tests?
3. Why should a test assert both status code and stored data?
4. What is a regression test?
5. Why are unsafe-input tests part of normal web quality?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: request object, response object, normal functions
END

QUESTION 2
BEGIN
  WATCH: isolated files, cleanup, no real data damage
END

QUESTION 3
BEGIN
  COMPARE: visible result, side effect, correctness
END

QUESTION 4
BEGIN
  ANSWER_WITH: test that prevents a fixed bug from returning
END

QUESTION 5
BEGIN
  CONSIDER: user input, validation, security, reliability
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `tempfile` documentation](https://docs.python.org/3.14/library/tempfile.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- Web handlers can be tested as normal Python when boundaries are clean.
- Temporary storage keeps tests safe and repeatable.
- Browser checks are useful, but they should not be the only quality gate.


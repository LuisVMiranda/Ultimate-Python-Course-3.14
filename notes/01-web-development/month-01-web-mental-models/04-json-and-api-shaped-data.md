# 04 - JSON And API-Shaped Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain JSON as a common data exchange format.
- Convert between JSON text and Python data with `json`.
- Validate basic API-shaped input before using it.
- Return structured error messages without exposing internals.
- Recognize privacy risks in request and response bodies.

## 🧠 Layman Explanation

JSON is a common way for programs to pass labeled information to each other. It looks similar to Python dictionaries and lists, but it is text that can travel across the web.

> Mental model: JSON is a shipping box for data; validation is checking the label and contents before using what arrived.

## 🌍 Why This Matters

Modern web apps constantly exchange JSON:

- Frontend apps send form data to APIs.
- Mobile apps request account and activity data.
- Backend services call other backend services.
- Tests compare expected response bodies.
- Logs and monitoring tools summarize structured events.

Because JSON arrives from outside your program, it must be parsed and checked before business logic trusts it.

## 📚 Concept Walkthrough

| JSON Idea | Python Equivalent | Example |
|---|---|---|
| Object | `dict` | `{"title": "Learn HTTP"}` |
| Array | `list` | `["python", "web"]` |
| String | `str` | `"open"` |
| Number | `int` or `float` | `42` |
| Boolean | `bool` | `true` / `false` |
| Null | `None` | `null` |

JSON is less flexible than Python. For example, JSON object keys are strings, and JSON does not have tuples, sets, comments, or Python objects.

## 💻 Code Example

Use `json.loads()` for incoming JSON text and `json.dumps()` for outgoing JSON text.

```python
import json


def parse_note_payload(raw_body: str) -> tuple[bool, dict[str, object]]:
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError:
        return False, {"error": "Body must be valid JSON"}

    if not isinstance(payload, dict):
        return False, {"error": "Body must be a JSON object"}

    title = payload.get("title")
    if not isinstance(title, str) or not title.strip():
        return False, {"error": "Title is required"}

    return True, {"title": title.strip()}


is_valid, result = parse_note_payload('{"title": " Learn JSON "}')
print(is_valid)
print(json.dumps(result, indent=2))
```

This function returns structured results instead of crashing or leaking a traceback to the caller.

## 🔐 Response Shape

APIs should return predictable shapes. A success and an error can both be JSON.

```python
import json
from http import HTTPStatus


def create_note_response(raw_body: str) -> tuple[int, str]:
    is_valid, result = parse_note_payload(raw_body)

    if not is_valid:
        body = {"ok": False, "error": result["error"]}
        return HTTPStatus.BAD_REQUEST.value, json.dumps(body)

    body = {"ok": True, "note": {"title": result["title"]}}
    return HTTPStatus.CREATED.value, json.dumps(body)
```

Notice that the error explains what the caller can fix. It does not include a traceback, local file path, environment variable, or secret.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Assuming valid JSON | Bad input crashes the app | Catch `JSONDecodeError`. |
| Assuming the top level is a dict | Arrays or strings may arrive | Check the parsed type. |
| Returning raw exceptions to clients | Leaks internals | Return safe error messages. |
| Logging full bodies | May expose private data | Log minimal metadata. |

## 💡 Reminder

Parsing answers "is this JSON?" Validation answers "is this JSON acceptable for this job?"

## 🧼 Clean-Code Lens

- Keep JSON parsing separate from domain actions.
- Validate required fields before using them.
- Return consistent response shapes.
- Use safe, caller-focused error messages.
- Avoid storing or printing sensitive body content.

## 🧪 Practice Tasks

1. Add validation for an optional `tags` field that must be a list of strings.
2. Reject titles longer than 80 characters.
3. Write a response shape for a missing title error.
4. List three kinds of body data that should not be logged.

## ✅ Knowledge Check

1. What is the difference between JSON text and Python data?
2. Which exception should you expect when JSON text is malformed?
3. Why should code check that the parsed payload is a dictionary?
4. What is the difference between parsing and validation?
5. Why should API errors avoid tracebacks?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: json.loads, isinstance, length limit, safe error shape
  WATCH: no full body logging and no full Python solution
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: text vs object, JSONDecodeError, top-level type, syntax vs rules, internal leakage
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `http.HTTPStatus`](https://docs.python.org/3.14/library/http.html)
- [MDN: Working with JSON](https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Objects/JSON)

## 🧭 Takeaways

- JSON is a text format for exchanging structured data.
- Parsed JSON still needs validation.
- API responses should have predictable shapes.
- Safe errors help callers without revealing internals.
- Request bodies can contain private information.

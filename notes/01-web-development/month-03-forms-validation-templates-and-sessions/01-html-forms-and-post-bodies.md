# HTML Forms And POST Bodies

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how a browser sends form fields to a Python web app.
- Parse `application/x-www-form-urlencoded` request bodies with `urllib.parse`.
- Keep raw request parsing separate from business validation.
- Identify security limits for form size, field count, and trusted values.

## 🧠 Layman Explanation

A form is a structured note from the browser to your server. The page asks for named pieces of information, the user fills them in, and the browser sends those name-value pairs back to Python. Python's job is not to believe the form. Python's job is to read it carefully, check it, and only then decide what to do.

> Key mental model: a submitted form is a request, not a fact.

## 🌍 Why This Matters

Most business web apps begin with forms: contact pages, login screens, profile editors, checkout steps, support tickets, and job application trackers. If a backend developer cannot parse form data safely, every later feature becomes fragile.

In professional systems, attackers and bugs can send forms that the browser UI never allowed: missing fields, repeated fields, huge fields, unexpected status values, or encoded characters. The server must be the final authority.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Habit |
|---|---|---|
| `GET` form | Sends fields in the URL query string | Use for searches and filters, not private data. |
| `POST` form | Sends fields in the request body | Use for creating or changing server-side state. |
| Field name | The key attached to one input | Use stable names like `company` and `role`. |
| Encoded body | Browser-safe text representation | Decode with a parser, not manual splitting. |
| Repeated field | One name can have several values | Decide whether your app allows one or many. |
| Boundary | The place raw input becomes app data | Parse first, validate second, store last. |

The common browser form encoding for simple forms is `application/x-www-form-urlencoded`. Python's `urllib.parse.parse_qs()` understands that shape and returns a dictionary where each field maps to a list of values.

## 💻 Code Example

This example parses a small job application form body. Notice that parsing does not yet mean validation.

```python
from dataclasses import dataclass
from urllib.parse import parse_qs


MAX_FORM_BYTES = 8_000
MAX_FORM_FIELDS = 20


@dataclass(frozen=True)
class ParsedForm:
    fields: dict[str, list[str]]

    def first(self, name: str) -> str:
        values = self.fields.get(name, [])
        if not values:
            return ""
        return values[0]


def parse_form_body(body: bytes, content_type: str) -> ParsedForm:
    if content_type != "application/x-www-form-urlencoded":
        raise ValueError("Unsupported form content type.")
    if len(body) > MAX_FORM_BYTES:
        raise ValueError("Form body is too large.")

    text = body.decode("utf-8", errors="replace")
    fields = parse_qs(
        text,
        keep_blank_values=True,
        strict_parsing=True,
        max_num_fields=MAX_FORM_FIELDS,
    )
    return ParsedForm(fields)


submitted = b"company=Northwind&role=Backend+Developer&status=applied"
form = parse_form_body(submitted, "application/x-www-form-urlencoded")
print(form.first("company"))
print(form.first("role"))
print(form.first("status"))
```

The `max_num_fields` limit matters. Without limits, a hostile or broken client could send a huge number of fields and waste server memory.

## ⚠️ Common Mistakes

- Splitting the body with `body.split("&")` instead of using a parser.
- Treating the first parsed value as automatically valid.
- Forgetting that a field can be missing or repeated.
- Accepting unlimited request bodies in a learning server.
- Putting private information in a `GET` query string.

## 💡 Reminder

Parsing answers "what did the browser send?" Validation answers "is this acceptable for our app?"

## 🧼 Clean-Code Lens

- Keep request-body parsing in a small boundary function.
- Decode bytes explicitly as UTF-8.
- Limit body size and field count.
- Return a plain data object instead of passing raw bytes deeper into the app.
- Do not store parsed values until validation succeeds.

## 🧪 Practice Tasks

1. Parse a body with a missing `role` field and print the empty result from `first("role")`.
2. Add a `source` field with values like `linkedin`, `referral`, and `company_site`.
3. Trigger the body-size check with an oversized byte string.
4. Explain why `GET /jobs/new?company=...` is a poor shape for creating a job application record.

## ✅ Knowledge Check

1. Why does `parse_qs()` return lists of values?
2. What is the difference between parsing and validation?
3. Why should form body size be limited?
4. Why is `POST` a better fit than `GET` for creating a record?
5. What can go wrong if you manually split form bodies on `&` and `=`?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: repeated field names, checkboxes, multiple values
END

QUESTION 2
BEGIN
  COMPARE: decode structure, enforce business rules
END

QUESTION 3
BEGIN
  WATCH: memory use, denial of service, accidental huge input
END

QUESTION 4
BEGIN
  CONSIDER: state change, privacy, URL logs
END

QUESTION 5
BEGIN
  LOOK_AT: percent encoding, plus spaces, repeated fields, malformed input
END
```

## 🔗 Resources

- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [MDN: Sending form data](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Forms/Sending_and_retrieving_form_data)

## 🧭 Takeaways

- Form input is untrusted request data.
- Use `urllib.parse` for form decoding instead of hand parsing.
- Limit request size before you decode or validate.
- Keep parsing, validation, and storage as separate steps.

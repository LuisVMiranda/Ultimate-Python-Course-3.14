# Template Layouts And Safe Rendering

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why templates improve maintainability.
- Render a reusable page layout with escaped content.
- Preserve user-entered form values safely after validation errors.
- Identify when a real template engine should replace small learning helpers.

## 🧠 Layman Explanation

A template is a reusable page pattern. Instead of rebuilding the whole page every time, you keep the shared frame in one place and fill in the changing parts. The dangerous part is that some changing parts come from users, so they must be escaped before becoming HTML.

> Key mental model: templates organize pages; escaping protects pages.

## 🌍 Why This Matters

Backend developers often work on server-rendered pages: dashboards, admin tools, onboarding forms, reports, and internal workflows. A good template boundary keeps HTML readable, avoids duplicated navigation, and reduces XSS risk by making escaping a default habit.

This course still uses small helpers rather than a framework template engine. The goal is to understand the rule before using a tool that automates it.

## 📚 Concept Walkthrough

| Template Piece | Job | Safety Rule |
|---|---|---|
| Layout | Shared page shell | Keep it boring and predictable. |
| Page title | Browser and heading text | Escape if it can vary from input. |
| Form value | Previously submitted input | Escape before putting inside attributes. |
| Error list | Validation messages | Escape messages or use known strings. |
| Link URL | Navigation target | Build from known routes. |
| Raw HTML | Intentional markup | Keep it internal, not user controlled. |

## 💻 Code Example

This example renders a form with preserved values and escaped error messages.

```python
from html import escape


def page_layout(title: str, body_html: str) -> str:
    safe_title = escape(title)
    return (
        "<!doctype html>"
        "<html lang=\"en\">"
        "<head>"
        "<meta charset=\"utf-8\">"
        f"<title>{safe_title}</title>"
        "</head>"
        "<body>"
        '<nav><a href="/applications">Applications</a></nav>'
        f"<main><h1>{safe_title}</h1>{body_html}</main>"
        "</body></html>"
    )


def render_error_list(errors: dict[str, str]) -> str:
    if not errors:
        return ""

    items = "".join(f"<li>{escape(message)}</li>" for message in errors.values())
    return f'<section aria-label="Form errors"><ul>{items}</ul></section>'


def render_application_form(values: dict[str, str], errors: dict[str, str]) -> str:
    def value(name: str) -> str:
        return escape(values.get(name, ""), quote=True)

    body = (
        f"{render_error_list(errors)}"
        '<form method="post" action="/applications">'
        "<label>Company "
        f'<input name="company" value="{value("company")}" required>'
        "</label>"
        "<label>Role "
        f'<input name="role" value="{value("role")}" required>'
        "</label>"
        "<label>Status "
        '<select name="status">'
        '<option value="applied">Applied</option>'
        '<option value="interview">Interview</option>'
        '<option value="offer">Offer</option>'
        '<option value="rejected">Rejected</option>'
        "</select>"
        "</label>"
        "<label>Posting URL "
        f'<input name="posting_url" value="{value("posting_url")}">'
        "</label>"
        "<label>Notes "
        f'<textarea name="notes">{escape(values.get("notes", ""))}</textarea>'
        "</label>"
        '<button type="submit">Save application</button>'
        "</form>"
    )
    return page_layout("New Application", body)


html = render_application_form(
    {"company": "A&B Labs", "role": "Backend <Python> Developer"},
    {"role": "Role must be 80 characters or fewer."},
)
print(html)
```

Notice the difference between escaped values and internal HTML. The `<form>` tags are trusted because the developer wrote them. The company and role are escaped because they came from outside.

## ⚠️ Common Mistakes

- Escaping visible text but forgetting attribute values.
- Rendering validation errors from raw exception messages.
- Building every page from a long unstructured string.
- Letting templates read directly from files, databases, or request objects.
- Keeping a hand-written template system after the app becomes complex.

## 💡 Reminder

Escape each user-controlled value in the context where it appears.

## 🧼 Clean-Code Lens

- Keep layout helpers separate from route handlers.
- Pass simple dictionaries or dataclasses into renderers.
- Build navigation URLs from known routes.
- Use `quote=True` when escaping values for HTML attributes.
- Move to a mature template engine when pages need inheritance, loops, macros, or consistent autoescaping.

## 🧪 Practice Tasks

1. Add a `location` field and preserve it after validation errors.
2. Render field-specific error messages beside each input.
3. Create a `render_applications_list()` function that escapes company and role.
4. Explain which parts of the example are trusted HTML and which parts are untrusted values.

## ✅ Knowledge Check

1. Why do templates help maintainability?
2. Why should form values be escaped before being placed back into an input?
3. What does `quote=True` protect when escaping attribute values?
4. Why should renderers avoid reading from storage directly?
5. When should a project move beyond hand-written template helpers?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: shared layout, less duplication, consistent navigation
END

QUESTION 2
BEGIN
  WATCH: user text, HTML interpretation, XSS foundation
END

QUESTION 3
BEGIN
  LOOK_AT: quotes inside attributes, broken markup
END

QUESTION 4
BEGIN
  COMPARE: rendering boundary, data boundary, testability
END

QUESTION 5
BEGIN
  CONSIDER: many pages, autoescaping, inheritance, framework support
END
```

## 🔗 Resources

- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `string` documentation](https://docs.python.org/3.14/library/string.html)
- [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- Templates reduce duplicated page structure.
- Escaping is still required when using hand-written template helpers.
- Attribute values need careful escaping too.
- Rendering should be a pure boundary that is easy to test.

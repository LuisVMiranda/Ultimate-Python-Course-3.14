# Rendering HTML Safely With Templates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why user text must be escaped before HTML output.
- Build a tiny string-template renderer for simple local pages.
- Keep rendering separate from note storage and route matching.
- Identify the difference between learning templates and production template engines.

## 🧠 Layman Explanation

HTML is the browser's instruction sheet. If your app copies a user's note directly into that sheet, the browser may treat the user's text as instructions instead of plain text. Escaping is how you tell the browser, "show this as text, do not run it as markup."

> Key mental model: every value from a user is text until you intentionally and safely place it into a page.

## 🌍 Why This Matters

Cross-site scripting, often shortened to XSS, happens when untrusted content becomes executable page content. You do not need to become a security expert in this lesson, but you do need the professional habit: never render user-controlled text as raw HTML.

Framework template engines usually escape values for you when used correctly. This month uses a small standard-library example so you understand why that feature matters.

## 📚 Concept Walkthrough

| Rendering Concern | Risk | Safer Habit |
|---|---|---|
| Note title | Could contain HTML tags | Escape before inserting into page. |
| Note body | Could contain script-like text | Escape and preserve line breaks intentionally. |
| Links | Could point to unexpected targets | Build URLs from known route patterns. |
| Error messages | Could repeat unsafe input | Escape or keep generic. |
| Templates | Could become hard to maintain | Keep templates small until a real engine is introduced. |

## 💻 Code Example

This renderer accepts note dictionaries and returns a small HTML page. It escapes title and body values before building the output.

```python
from dataclasses import dataclass
from html import escape


@dataclass(frozen=True)
class Note:
    note_id: int
    title: str
    body: str


def render_note_item(note: Note) -> str:
    safe_title = escape(note.title)
    safe_body = escape(note.body).replace("\n", "<br>")
    return (
        "<article>"
        f"<h2>{safe_title}</h2>"
        f"<p>{safe_body}</p>"
        f'<a href="/notes/{note.note_id}">Open note</a>'
        "</article>"
    )


def render_notes_page(notes: list[Note]) -> str:
    items = "\n".join(render_note_item(note) for note in notes)
    return (
        "<!doctype html>"
        "<html lang=\"en\">"
        "<head><meta charset=\"utf-8\"><title>Notes</title></head>"
        "<body>"
        "<h1>Personal Notes</h1>"
        '<p><a href="/notes/new">Create a note</a></p>'
        f"{items}"
        "</body></html>"
    )


notes = [
    Note(1, "Python <Basics>", "Remember to escape user text."),
    Note(2, "Web", "Routes first.\nTemplates second."),
]
print(render_notes_page(notes))
```

This is intentionally modest. It is not trying to replace Jinja, Django templates, or another production template engine. It teaches the security habit before the tool.

## ⚠️ Common Mistakes

- Escaping the whole final page instead of escaping individual user values.
- Escaping titles but forgetting note bodies or error messages.
- Building links from raw user input.
- Mixing storage reads directly into template strings.
- Treating a hand-written mini-template system as a long-term production choice.

## 💡 Reminder

Escape user text at the moment it enters HTML.

## 🧼 Clean-Code Lens

- Put rendering helpers in their own module.
- Keep rendering functions pure: input data in, HTML string out.
- Escape every user-controlled value.
- Keep templates small and predictable while learning.
- Move to a real template engine when layout reuse, inheritance, or larger pages become important.

## 🧪 Practice Tasks

1. Render a note title that contains `<strong>urgent</strong>` and inspect the output.
2. Add an empty-state message when the notes list is empty.
3. Create a `render_error_page()` helper that escapes the message.
4. Explain when you would stop using manual string templates.

## ✅ Knowledge Check

1. What does `html.escape()` protect against in this lesson?
2. Why should the renderer not read notes from disk directly?
3. Why is replacing `\n` with `<br>` done after escaping?
4. What is one advantage of a production template engine?
5. Why are links safer when built from known route patterns?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: HTML injection, XSS foundation, display as text
END

QUESTION 2
BEGIN
  COMPARE: rendering boundary, storage boundary, testability
END

QUESTION 3
BEGIN
  WATCH: user markup first, intentional markup second
END

QUESTION 4
BEGIN
  CONSIDER: autoescaping, layout reuse, template inheritance
END

QUESTION 5
BEGIN
  LOOK_AT: allowlisted paths, no attacker-controlled target
END
```

## 🔗 Resources

- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `string` documentation](https://docs.python.org/3.14/library/string.html)
- [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- Rendering is a security boundary because browsers interpret HTML.
- Escape user-controlled values before inserting them into a page.
- Tiny templates are useful for learning, but production apps usually use a real template engine.


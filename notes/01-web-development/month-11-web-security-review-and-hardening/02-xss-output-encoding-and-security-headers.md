# XSS, Output Encoding, and Security Headers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain cross-site scripting in plain language.
- Escape browser-visible text before placing it in HTML.
- Build a small response helper with security-minded headers.
- Avoid unsafe redirects and mixed output contexts.
- Describe what security headers can and cannot fix.

## 🧠 Layman Explanation

Cross-site scripting, usually shortened to XSS, happens when an app lets user-controlled text become browser instructions. It is like letting a visitor write a sticky note on your office wall, but the sticky note can secretly press buttons, read pages, or trick other visitors.

The main defense is context-aware output encoding: turn dangerous characters into harmless text before the browser interprets them.

> Key mental model: data from users should appear as text, not become instructions.

Security headers add guardrails for the browser, but they do not replace correct escaping.

## 🌍 Why This Matters

Web apps display names, messages, comments, task titles, profile fields, search terms, and validation errors. If the app renders those values directly into HTML, one user's text may affect another user's browser.

Professional backend developers must understand this even when using a framework or template engine. Frameworks help, but developers still choose where text goes: HTML body, attributes, URLs, JavaScript, JSON, headers, and logs all have different rules.

## 📚 Concept Walkthrough

| Context | Risk | Safer Habit |
|---|---|---|
| HTML text | Markup can be interpreted | Use `html.escape()` for text nodes |
| HTML attribute | Quotes can break attributes | Escape quotes and keep attributes simple |
| URL redirect | User can send people to a hostile site | Allow only local paths or approved hosts |
| JavaScript string | Text can become code | Avoid injecting user data into inline scripts |
| HTTP headers | Newline tricks can corrupt responses | Reject control characters |
| Security headers | Browser behavior may be too permissive | Set conservative defaults and test them |

Escaping depends on the output context. HTML escaping is correct for HTML text, but it is not a universal sanitizer for every place data can go.

## 💻 Code Example

This small renderer escapes note titles and content, rejects unsafe redirects, and attaches basic response headers.

```python
from dataclasses import dataclass
from html import escape
from http import HTTPStatus
from urllib.parse import urlparse


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    body: str
    headers: dict[str, str]


@dataclass(frozen=True)
class Note:
    title: str
    body: str


def security_headers() -> dict[str, str]:
    return {
        "Content-Type": "text/html; charset=utf-8",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "same-origin",
        "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
        "Cache-Control": "no-store",
    }


def render_note_page(note: Note) -> Response:
    safe_title = escape(note.title, quote=True)
    safe_body = escape(note.body, quote=True)
    html = f"""<!doctype html>
<html lang="en">
<head><title>{safe_title}</title></head>
<body>
  <main>
    <h1>{safe_title}</h1>
    <p>{safe_body}</p>
  </main>
</body>
</html>"""
    return Response(status=HTTPStatus.OK, body=html, headers=security_headers())


def safe_local_redirect(target: str) -> Response:
    parsed = urlparse(target)
    is_local_path = parsed.scheme == "" and parsed.netloc == "" and target.startswith("/")
    if not is_local_path or target.startswith("//"):
        target = "/"
    headers = security_headers() | {"Location": target}
    return Response(status=HTTPStatus.SEE_OTHER, body="", headers=headers)


if __name__ == "__main__":
    note = Note(title="<Budget>", body="Review <script>alert('x')</script>")
    response = render_note_page(note)
    print(response.body)
    print(safe_local_redirect("https://example.invalid/login").headers["Location"])
```

The example uses simple server-side rendering. In a template engine, you should still understand whether autoescaping is enabled and where you have manually marked text as safe.

## ⚠️ Common Mistakes

- Escaping input once and assuming it is safe forever.
- Escaping for HTML text, then placing the same value inside JavaScript or a URL.
- Adding a Content Security Policy while still rendering dangerous HTML.
- Redirecting to any `next=` URL without checking whether it is local.
- Showing raw user input inside validation error pages.
- Forgetting that admin pages are also attack surfaces.

## 💡 Reminder

Escape at output time for the exact place where the value is being rendered.

## 🧼 Clean-Code Lens

- Put HTML response headers in one helper so routes stay consistent.
- Keep redirect validation in one small function.
- Avoid inline JavaScript in beginner server-rendered examples.
- Name variables `safe_title` or `escaped_title` only after they are actually escaped.
- Test rendered output with attack-shaped strings, not only normal text.

## 🧪 Practice Tasks

1. Add `security_headers()` to a previous server-rendered app.
2. Render a note title containing `<script>` and verify it appears as text.
3. Add a `safe_local_redirect()` helper for a login flow.
4. Test that `https://evil.example` and `//evil.example` redirect to `/`.
5. Explain why `html.escape()` does not make a value safe for every context.
6. Add one residual-risk note about using a real template engine and framework middleware.

## ✅ Knowledge Check

1. What does XSS allow attacker-controlled text to become?
2. Why should escaping happen at output time?
3. What is the purpose of `X-Content-Type-Options: nosniff`?
4. Why is an unvalidated `next=` redirect dangerous?
5. Why does a Content Security Policy not replace output encoding?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: text becoming browser instructions
  CONSIDER: context changes; output location decides escaping
  CONSIDER: browser content-type guardrail
  CONSIDER: open redirect and phishing path
  WATCH: headers reduce damage but do not fix unsafe rendering
END
```

## 🔗 Resources

- [Official Python documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python documentation: urllib.parse](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python documentation: http.HTTPStatus](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [OWASP Content Security Policy Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html)

## 🧭 Takeaways

- User-controlled text must not become browser instructions.
- Escape for the specific output context.
- Security headers are useful guardrails, not substitutes for safe rendering.

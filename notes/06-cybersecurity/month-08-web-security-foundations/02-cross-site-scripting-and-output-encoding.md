# 02 - Cross-Site Scripting and Output Encoding

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain cross-site scripting in everyday language.
- Distinguish validation, escaping, encoding, and sanitization.
- Use Python's `html.escape()` for simple HTML text output.
- Explain why URL and JavaScript contexts need different controls.
- Review template patterns for output-encoding weaknesses.

## 🧠 Layman Explanation

Cross-site scripting, usually shortened to XSS, happens when a page treats untrusted text as browser instructions. Imagine a customer writing a note on a receipt, and the cashier accidentally reads the note as a command to open the cash register.

In a web page, the browser reads HTML, attributes, URLs, CSS, and JavaScript differently. Safe text in one place may be dangerous in another place. That is why professional developers choose an output control based on the exact context.

> Mental model: user text should be displayed as text, not interpreted as browser code.

## 🌍 Why This Matters

XSS can lead to account impersonation, stolen session data, fake actions, misleading content, and privacy exposure. Modern frameworks often auto-escape templates, but bugs still happen when developers disable escaping, build HTML by hand, render unsafe rich text, or place user-controlled values inside risky contexts.

Python developers need the concept even when using frameworks. The framework may help, but the developer still chooses where data goes.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Safer Habit |
|---|---|---|
| Validation | Check whether input is acceptable | Limit usernames to expected characters |
| Output encoding | Convert special characters before rendering | Use HTML escaping for text nodes |
| HTML context | Text between tags | Escape `&`, `<`, `>`, quotes when needed |
| Attribute context | Text inside tag attributes | Escape and restrict allowed values |
| URL context | Text inside links | Allowlist schemes and quote path/query pieces |
| Dangerous context | Browser code areas | Avoid placing user text in scripts or event handlers |

Encoding is not one universal operation. HTML text, HTML attributes, JavaScript strings, CSS, and URLs are parsed by different browser rules.

## 💻 Code Example

```python
from __future__ import annotations

import html
from urllib.parse import quote, urlsplit


ALLOWED_PROFILE_SCHEMES = {"https"}


def safe_display_name(raw_name: str) -> str:
    name = " ".join(raw_name.split())
    if not 1 <= len(name) <= 80:
        raise ValueError("display name must be 1-80 visible characters")
    return html.escape(name, quote=True)


def safe_profile_link(raw_url: str) -> str:
    parsed = urlsplit(raw_url.strip())
    if parsed.scheme not in ALLOWED_PROFILE_SCHEMES or not parsed.netloc:
        raise ValueError("profile links must use https and include a host")
    safe_path = quote(parsed.path or "/", safe="/")
    return parsed._replace(path=safe_path, query="", fragment="").geturl()


def render_profile_card(display_name: str, profile_url: str) -> str:
    safe_name = safe_display_name(display_name)
    safe_link = html.escape(safe_profile_link(profile_url), quote=True)
    return f'<article><h2>{safe_name}</h2><a href="{safe_link}">Profile</a></article>'


if __name__ == "__main__":
    print(render_profile_card("Ava <script>", "https://example.com/users/Ava Smith"))
```

This example is intentionally small. It normalizes the name, encodes it for HTML, allowlists `https` profile links, quotes unsafe URL path characters, and escapes the final attribute value.

## ⚠️ Common Mistakes

- Escaping input at storage time instead of encoding at output time.
- Assuming one escaping function is correct for every browser context.
- Allowing `javascript:` or `data:` links in user-controlled URLs.
- Disabling a framework's auto-escaping without a documented reason.
- Rendering user-provided rich HTML without a trusted sanitizer and policy.
- Treating Content Security Policy as a replacement for correct output encoding.

## 💡 Reminder

Choose the output defense for the browser context where the value will appear.

## 🧼 Clean-Code Lens

- Keep rendering helpers small and context-specific.
- Name helpers after the context, such as `safe_display_name`.
- Validate URL schemes before rendering links.
- Avoid hand-built HTML for complex templates when a framework can auto-escape.
- Keep unsafe rich-text features out of beginner projects unless a trusted sanitizer is intentionally introduced.

## 🧪 Practice Tasks

1. Add a rule that display names cannot contain control characters.
2. Change `safe_profile_link()` so only `example.com` hosts are allowed.
3. Explain why `html.escape()` is not enough for JavaScript string context.
4. Write a review note for a template that uses an unsafe "raw HTML" feature.
5. Add a test case for a display name containing quotes.

## ✅ Knowledge Check

1. What does XSS mean in plain language?
2. Why should output encoding happen near the output context?
3. Why is a URL context different from an HTML text context?
4. What is risky about allowing `javascript:` links?
5. Why should framework escape hatches be reviewed carefully?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: browser interprets untrusted text as instructions
END

CHECK 2
BEGIN
  CONSIDER: HTML, attribute, URL, JavaScript, context-specific rules
END

CHECK 3
BEGIN
  CONSIDER: parsing rules, scheme, path, query, browser navigation
END

CHECK 4
BEGIN
  CONSIDER: code execution, user-controlled destination, scheme allowlist
END

CHECK 5
BEGIN
  CONSIDER: auto-escaping bypass, rich text, sanitizer, documented reason
END
```

## 🔗 Resources

- [Python 3.14 `html`](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [OWASP DOM Based XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/DOM_based_XSS_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- XSS prevention is about keeping untrusted text from becoming browser code.
- Encoding must match the output context.
- Framework protections help, but escape hatches and hand-built HTML still need review.

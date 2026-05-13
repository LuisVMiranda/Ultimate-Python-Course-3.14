# 02 - Template Strings and Safe Rendering

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how template string literals differ from f-strings.
- Inspect the static and dynamic parts of a t-string.
- Build a small renderer that escapes dynamic HTML values.
- Identify why t-strings are for trusted program templates, not untrusted user templates.
- Keep rendering policy separate from data validation.

## 🧠 Layman Explanation

An f-string makes a finished string immediately. A template string, written with a `t` prefix, gives your program the pieces before the final text is assembled. It is like receiving a recipe card with the fixed words in one column and the ingredients in another column.

That matters when your program needs a policy. For example, an HTML report should escape customer names, notes, and statuses before placing them on a page. If you already turned everything into one string, it is harder to know which text was fixed by the programmer and which text came from data.

> Mental model: an f-string says "make the final text now"; a t-string says "show me the parts so I can render them responsibly."

## 🌍 Why This Matters

Reports, emails, dashboards, logs, and command output often mix fixed text with dynamic data. The dangerous habit is treating all text as equally trusted. A label written by the developer is different from a value read from a CSV file.

Template strings help when the template is trusted code and the dynamic values need custom handling. They do not make untrusted input safe by themselves. They give your program a structured object so your renderer can decide what to escape, format, redact, or reject.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| f-string | Produces a finished `str` | Human-readable messages when no custom policy is needed |
| t-string | Produces a `Template` object | Custom renderers, safe report output, structured formatting |
| Static string | Text written directly in the template | Trusted labels and markup from your code |
| Interpolation | Dynamic expression inside `{}` | Values that need rendering policy |
| Conversion | `!s`, `!r`, or `!a` marker | Renderer decides whether to apply it |
| Format spec | Text after `:` in an interpolation | Renderer decides which specs are allowed |

## 💻 Inspecting a Template

```python
from string.templatelib import Template


def describe_template(template: Template) -> dict[str, object]:
    return {
        "strings": template.strings,
        "values": template.values,
        "interpolation_count": len(template.interpolations),
    }


customer = "Ava"
total = 125.5
template = t"Customer {customer} owes {total:.2f}."

summary = describe_template(template)
print(summary["interpolation_count"])
```

The template contains fixed strings and interpolation objects. The expression values were evaluated when the t-string was created, but the final rendering is still up to your code.

## 💻 Safe HTML Rendering Example

This renderer treats static template strings as trusted code and escapes every dynamic value before inserting it into HTML:

```python
from html import escape
from string.templatelib import Interpolation, Template, convert


ALLOWED_FORMATS = {"", ".2f"}


def render_html(template: Template) -> str:
    pieces: list[str] = []

    for part in template:
        if isinstance(part, str):
            pieces.append(part)
            continue

        if not isinstance(part, Interpolation):
            raise TypeError(f"Unsupported template part: {type(part).__name__}")

        if part.format_spec not in ALLOWED_FORMATS:
            raise ValueError(f"Unsupported format: {part.format_spec!r}")

        value = convert(part.value, part.conversion)
        if part.format_spec:
            value = format(value, part.format_spec)

        pieces.append(escape(str(value), quote=True))

    return "".join(pieces)


def render_customer_row(name: str, balance: float, status: str) -> str:
    return render_html(
        t"<tr><td>{name}</td><td>{balance:.2f}</td><td>{status}</td></tr>"
    )
```

If `name` contains `<script>`, the renderer escapes it. The row still displays the customer name as text, but it does not become executable markup.

## 🔐 Security Boundary

| Input | Trusted? | Policy |
|---|---|---|
| Template literal written in your source file | Usually trusted | Review in code review |
| Customer name from CSV | Untrusted | Escape before HTML output |
| Report note from user input | Untrusted | Escape, length-limit, and validate |
| Format spec in source code | Trusted but still constrained | Allowlist supported formats |
| Template text loaded from a file controlled by users | Untrusted | Do not treat it as Python t-string code |

T-strings are Python syntax. Do not accept random user text and try to execute or evaluate it as a t-string. That would turn report rendering into code execution.

## ⚠️ Common Mistakes

- Thinking a t-string automatically escapes values.
- Treating user-supplied templates as safe Python code.
- Applying every possible format spec without deciding whether it belongs in your renderer.
- Logging full template values when they may include private data.
- Mixing validation, rendering, and file writing in one large function.
- Using f-strings for HTML output where dynamic values should be escaped separately.

## 💡 Reminder

Template strings give you structure. Safety still comes from the renderer you write and the boundaries you enforce.

## 🧼 Clean-Code Lens

- Keep renderer functions small and policy-focused.
- Escape dynamic values at the last responsible moment.
- Allowlist supported format specs.
- Keep trusted template code in source control.
- Validate records before rendering them.
- Test malicious-looking values as normal input, not as a special afterthought.

## 🧪 Practice Tasks

1. Add support for a percent format such as `.1%` to `ALLOWED_FORMATS`.
2. Write a test where a customer name contains `<b>VIP</b>` and should render as text.
3. Add a maximum length check before rendering a free-form customer note.
4. Create a plain-text renderer that does not use HTML escaping but still applies conversions and allowed formats.
5. Explain in a short paragraph why a user-uploaded template file should not be evaluated as Python code.

## ✅ Knowledge Check

1. What does a t-string produce?
2. Why is a t-string useful for safe report rendering?
3. Does a t-string automatically make untrusted data safe?
4. Why should a renderer allowlist format specs?
5. Which parts of the example belong in validation, rendering, and file output?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: ALLOWED_FORMATS, format(value, spec), test expected output
END

TASK 2
BEGIN
  CONSIDER: html.escape, literal less-than signs, no executable markup
END

TASK 3
BEGIN
  CONSIDER: validation before rendering, clear error, privacy-safe message
END

TASK 4
BEGIN
  CONSIDER: same Template iteration, no html.escape, conversion policy remains
END

TASK 5
BEGIN
  CONSIDER: Python syntax, code execution risk, trusted source templates only
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: Template object, static strings, interpolations, explicit escaping, allowlist, separation of concerns
END
```

## 🔗 Resources

- [Python 3.14 `string.templatelib` documentation](https://docs.python.org/3.14/library/string.templatelib.html)
- [Python 3.14 template string literal syntax](https://docs.python.org/3.14/reference/lexical_analysis.html#t-strings)
- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)

## 🧭 Takeaways

- T-strings return structured `Template` objects instead of final strings.
- Static template text and dynamic values can be handled differently.
- Escaping is a renderer policy, not an automatic t-string feature.
- User-controlled template code is a code-execution risk.
- Safe rendering is easier when validation, rendering, and writing stay separate.


# 02 - URLs, Paths, And Query Strings

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the parts of a URL in plain language.
- Parse URLs with `urllib.parse`.
- Distinguish scheme, host, path, and query string.
- Convert query parameters into useful Python data.
- Avoid unsafe manual URL parsing habits.

## 🧠 Layman Explanation

A URL is like a delivery address plus instructions. The address says where to go. The path says which room or shelf to visit. The query string adds optional filters like "only show open tasks" or "sort by date."

> Mental model: a URL is not just text; it is a structured address that should be parsed with URL tools.

## 🌍 Why This Matters

Python web developers constantly work with URLs:

- Routing requests to the right function.
- Reading filters such as `?status=open`.
- Building links for templates, emails, and redirects.
- Validating callback URLs from integrations.
- Avoiding security bugs caused by trusting user-controlled URLs.

Manual string splitting often works for one example and breaks on real data. Professional code uses parsers that understand URL rules.

## 📚 Concept Walkthrough

Consider this URL:

```text
https://example.com/tasks?status=open&limit=10
```

| Part | Value | Meaning |
|---|---|---|
| Scheme | `https` | The protocol used to communicate. |
| Host | `example.com` | The server name. |
| Path | `/tasks` | The resource being requested. |
| Query string | `status=open&limit=10` | Optional filters or inputs. |
| Query parameter | `status=open` | One key/value pair inside the query. |

Query strings are convenient, but they are also visible in browser history, server logs, analytics tools, and shared links. Do not place secrets in them.

## 💻 Code Example

Use `urllib.parse.urlsplit()` and `urllib.parse.parse_qs()` instead of handwritten splitting.

```python
from urllib.parse import parse_qs, urlsplit


def summarize_url(raw_url: str) -> dict[str, object]:
    parsed = urlsplit(raw_url)
    query = parse_qs(parsed.query, keep_blank_values=True)

    return {
        "scheme": parsed.scheme,
        "host": parsed.netloc,
        "path": parsed.path or "/",
        "query": query,
    }


summary = summarize_url("https://example.com/tasks?status=open&limit=10")
print(summary["scheme"])
print(summary["path"])
print(summary["query"])
```

`parse_qs()` returns lists because a query parameter can appear more than once:

```text
tag=python&tag=web
```

That is not an error. It is a real web pattern.

## 🔐 Safety And Validation

URLs often come from users, emails, logs, redirects, and third-party services. Treat them as untrusted input.

```python
from urllib.parse import urlsplit


ALLOWED_SCHEMES = {"http", "https"}


def validate_public_url(raw_url: str) -> tuple[bool, str]:
    parsed = urlsplit(raw_url)

    if parsed.scheme not in ALLOWED_SCHEMES:
        return False, "Unsupported URL scheme"

    if not parsed.netloc:
        return False, "URL must include a host"

    if "@" in parsed.netloc:
        return False, "Credentials in URLs are not allowed"

    return True, "URL accepted"
```

This is not a complete production URL security system, but it teaches the correct instinct: parse first, validate second, use third.

## ⚠️ Common Mistakes

| Mistake | Example | Safer Habit |
|---|---|---|
| Splitting URLs with `"/"` | `url.split("/")` | Use `urlsplit()`. |
| Assuming one value per query key | `tag=python&tag=web` | Expect lists from `parse_qs()`. |
| Putting secrets in query strings | `?token=abc` | Use safer authenticated channels later. |
| Trusting redirect URLs | `next=https://bad.example` | Validate scheme, host, and purpose. |

## 💡 Reminder

URLs are user-controlled data at the web boundary. Parse them deliberately.

## 🧼 Clean-Code Lens

- Name raw strings as `raw_url` until parsed.
- Keep URL parsing in a small helper function.
- Validate scheme and host before using external URLs.
- Avoid storing full URLs in logs when they may contain private query data.
- Preserve repeated query parameters instead of silently dropping them.

## 🧪 Practice Tasks

1. Parse `https://shop.example/orders?status=paid&status=shipped&page=2`.
2. Write a helper that returns `"/"` when a URL path is empty.
3. Add validation that rejects URLs with unsupported schemes.
4. Describe why `?password=secret` is unsafe even if the page uses HTTPS.

## ✅ Knowledge Check

1. What is the difference between a path and a query string?
2. Why does `parse_qs()` return lists?
3. Why is manual URL splitting fragile?
4. Which URL part usually identifies the server?
5. Why should secrets not be placed in query strings?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: urlsplit, parse_qs, default path, allowed schemes
  WATCH: repeated keys and private query values
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: resource path, filters, repeated parameters, parser, host, logs/history
END
```

## 🔗 Resources

- [Python 3.14 `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `http.server` request path notes](https://docs.python.org/3.14/library/http.server.html)
- [MDN: What is a URL?](https://developer.mozilla.org/en-US/docs/Learn/Common_questions/Web_mechanics/What_is_a_URL)

## 🧭 Takeaways

- URLs have structured parts.
- Query strings can hold multiple values for the same key.
- URL parsing belongs at the application boundary.
- User-provided URLs need validation before use.
- Secrets in URLs are easy to leak.

# API Mental Models, URLs, Requests, and Responses

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain an API as a structured conversation between programs.
- Identify the main parts of a URL, request, response, status code, headers, and JSON body.
- Build a small URL safely from known pieces.
- Avoid common beginner mistakes around untrusted URLs and private response data.

## 🧠 Layman Explanation

An API is like a service desk for software. Your script asks for something using a clearly written request, and the service answers with a clearly shaped response. The request needs the right address, method, headers, and sometimes a body. The response needs to be checked before your program trusts it.

> Key mental model: an API call is not just "getting data"; it is a contract with an address, rules, limits, and failure cases.

## 🌍 Why This Matters

Automation scripts often need to pull data from ticket systems, project tools, payment systems, inventory systems, dashboards, and internal services. In real work, the difference between a helpful API script and a risky one is usually not fancy code. It is careful handling of URLs, timeouts, secrets, status codes, and unexpected data.

| API Piece | Everyday Meaning | Professional Habit |
|---|---|---|
| URL | The address of the service desk | Build from trusted base URLs, not random user text. |
| Method | The kind of request | Use `GET` for reading before learning writes. |
| Header | Extra note attached to the request | Never print authentication headers. |
| Status code | The service's result signal | Treat non-2xx as a branch, not a surprise. |
| JSON body | Structured answer | Validate shape before using values. |

## 📚 Concept Walkthrough

Most beginner automation should start with read-only `GET` requests. Reading is still not risk-free: URLs can point to the wrong host, responses can include private data, and a server can be slow or unavailable. A good script is explicit about what host it contacts, how long it will wait, and what fields it will publish.

URLs are also data. Use `urllib.parse.urljoin()` for joining a trusted base URL and path, then inspect the parsed result with `urlsplit()` when you need to enforce the scheme and host.

## 💻 Code Example

```python
from urllib.parse import urljoin, urlsplit


ALLOWED_HOSTS = {"api.example.test"}


def build_endpoint(base_url: str, path: str) -> str:
    """Build an API endpoint from a trusted base URL and relative path."""
    endpoint = urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))
    parts = urlsplit(endpoint)

    if parts.scheme != "https":
        raise ValueError("API endpoints must use https.")
    if parts.hostname not in ALLOWED_HOSTS:
        raise ValueError(f"Host is not allowlisted: {parts.hostname}")

    return endpoint


def describe_request(base_url: str, path: str) -> dict[str, str]:
    endpoint = build_endpoint(base_url, path)
    return {
        "method": "GET",
        "url": endpoint,
        "expected_response": "JSON object with records and metadata",
    }


if __name__ == "__main__":
    request_plan = describe_request("https://api.example.test/v1", "tickets")
    print(request_plan)
```

This example does not make a network request yet. It teaches the safer first step: describe and validate the address before your script talks to anything.

## ⚠️ Common Mistakes

- Treating a URL string as harmless because it "looks like text."
- Building URLs with string concatenation and accidentally losing slashes or changing hosts.
- Publishing whole API responses without checking for emails, names, tokens, or internal IDs.
- Assuming every API error means the same thing.
- Forgetting that read-only API calls can still expose private information.

## 💡 Reminder

Validate the destination before the request, then validate the response before using the data.

## 🧼 Clean-Code Lens

- Keep URL construction in one small function.
- Use an allowlist for known hosts.
- Return simple request plans that are easy to test.
- Separate request planning from network execution.
- Avoid logging full URLs when query strings may contain secrets.

## 🧪 Practice Tasks

1. Add a second allowlisted host named `sandbox.example.test`.
2. Change `describe_request()` so it also returns a `"timeout_seconds"` key.
3. Write down what should happen if `path` starts with `https://evil.example.test/`.
4. Design a short list of response fields that are safe to publish in a report.

## ✅ Knowledge Check

1. What parts of an API call are included in a request?
2. Why should scripts validate the host before making a request?
3. What is the difference between a status code and a JSON body?
4. Why can a read-only `GET` request still create a privacy problem?
5. What does `urlsplit()` help you inspect?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: URL, method, headers, body, status code, response body
  WATCH: host allowlist, private response fields, query-string secrets
END

PRACTICE
BEGIN
  CONSIDER: ALLOWED_HOSTS, timeout metadata, urljoin behavior, safe fields
  WATCH: absolute path input that changes destination
END
```

## 🔗 Resources

- [Official Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Mozilla Developer Network: HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)

## 🧭 Takeaways

- APIs are structured conversations, not magic data sources.
- Build and validate endpoints before contacting them.
- Treat URLs, response data, and report output as safety boundaries.


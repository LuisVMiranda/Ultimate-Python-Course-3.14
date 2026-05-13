# 01 - Web Requests And Responses

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the request/response cycle in everyday language.
- Identify the client, server, request, and response in a web interaction.
- Represent a simple web request as Python data.
- Separate web transport ideas from business logic.
- Recognize why logs and request data can expose private information.

## 🧠 Layman Explanation

Using the web is like placing an order at a counter. You ask for something, the worker checks what you asked for, and the worker gives back either the item or a clear explanation that it cannot be provided.

In web development, the browser or API client is the customer. The server is the counter. The request is the order. The response is what comes back.

> Mental model: a web app is a disciplined conversation where each request should produce one clear response.

## 🌍 Why This Matters

Every Python web framework exists to manage this conversation. FastAPI, Django, Flask, Starlette, and other tools add routing, validation, templates, databases, middleware, and deployment features, but they still depend on the same basic shape:

| Part | Everyday Meaning | Web Meaning |
|---|---|---|
| Client | The person asking | Browser, mobile app, CLI, or another service |
| Server | The person responding | Program that receives network requests |
| Request | The order | Method, URL, headers, and optional body |
| Response | The result | Status code, headers, and optional body |
| Business logic | The real work | Rules like "create note" or "show invoice" |

Professionals debug web systems by asking: what request arrived, what code handled it, what response left, and what evidence proves that behavior?

## 📚 Concept Walkthrough

The first job is to stop seeing a web page as magic. A request contains structured parts:

| Request Part | Example | Why It Matters |
|---|---|---|
| Method | `GET` | Tells the server the intent. |
| Target | `/notes?tag=python` | Names the resource and filters. |
| Headers | `Accept: application/json` | Adds metadata about the request. |
| Body | `{"title": "Plan"}` | Carries data for creation or updates. |

A response also has structured parts:

| Response Part | Example | Why It Matters |
|---|---|---|
| Status code | `200` | Machine-readable result category. |
| Headers | `Content-Type: application/json` | Explains response metadata. |
| Body | `{"items": []}` | Carries the returned data. |

## 💻 Code Example

This example does not open a network port. It models a request as data first, which is easier to test.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class WebRequest:
    method: str
    target: str
    headers: dict[str, str]
    body: str = ""


@dataclass(frozen=True)
class WebResponse:
    status_code: int
    headers: dict[str, str]
    body: str


def handle_health_check(request: WebRequest) -> WebResponse:
    if request.method != "GET":
        return WebResponse(
            status_code=405,
            headers={"Content-Type": "text/plain"},
            body="Method not allowed",
        )

    if request.target != "/health":
        return WebResponse(
            status_code=404,
            headers={"Content-Type": "text/plain"},
            body="Not found",
        )

    return WebResponse(
        status_code=200,
        headers={"Content-Type": "application/json"},
        body='{"status": "ok"}',
    )


example_request = WebRequest(
    method="GET",
    target="/health",
    headers={"Accept": "application/json"},
)

example_response = handle_health_check(example_request)
print(example_response.status_code)
print(example_response.body)
```

The function has no hidden global state and no network dependency. That makes it a good teaching model before adding a framework.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Mixing request parsing with business rules | Code becomes hard to test | Parse first, then call a small function. |
| Treating every error as `500` | Clients cannot react correctly | Return specific status categories. |
| Logging full bodies and headers | Secrets and private data leak | Log minimal metadata and redact sensitive values. |
| Assuming browser-only clients | APIs also serve scripts and mobile apps | Design around HTTP, not one screen. |

## 💡 Reminder

Before learning a framework, learn the shape of the conversation it is managing.

## 🧼 Clean-Code Lens

- Store request data in clear structures.
- Keep one function responsible for one decision.
- Return explicit response objects instead of printing from deep logic.
- Treat request data as untrusted until checked.
- Avoid logging passwords, cookies, authorization headers, or private body content.

## 🧪 Practice Tasks

1. Add a `POST /echo` case that returns the request body as text.
2. Add a response for `GET /version` that returns a small JSON string.
3. Write down which request fields should not be logged in a real system.
4. Explain why `handle_health_check()` is easier to test than code that immediately starts a server.

## ✅ Knowledge Check

1. What is the difference between a client and a server?
2. Which part of a response tells software whether the request succeeded?
3. Why should request bodies be treated as untrusted?
4. What is one reason to keep parsing separate from business logic?
5. Why is logging full request data risky?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: method, target, body, response object
  WATCH: avoid printing secrets or full payloads
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: requester vs responder, status code, validation, testability, privacy leak
END
```

## 🔗 Resources

- [Python 3.14 `http` module](https://docs.python.org/3.14/library/http.html)
- [Python 3.14 `http.server` documentation](https://docs.python.org/3.14/library/http.server.html)
- [MDN: An overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview)

## 🧭 Takeaways

- Web development starts with the request/response loop.
- A request is structured data, not magic.
- A response should communicate success or failure clearly.
- Testable web code keeps core decisions separate from network setup.
- Privacy-aware developers log less than beginners think they need.

# 05 - Local HTTP Explorer With The Standard Library

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what Python's `http.server` can and cannot do.
- Build a tiny local-only HTTP handler for exploration.
- Send JSON responses with explicit headers.
- Avoid presenting development tools as production servers.
- Identify safety issues in local request logging.

## 🧠 Layman Explanation

A local server is like a practice counter in your own room. You can rehearse the request/response conversation without opening a real shop to the public.

Python includes `http.server`, which is useful for learning and local experiments. It is not a production web framework and should not be treated as one.

> Mental model: use `http.server` as a microscope for HTTP, not as the foundation of a real public app.

## 🌍 Why This Matters

Before adding a framework, it helps to see what a server actually receives and sends. A local explorer can teach:

- How a handler receives a method and path.
- Why headers must be completed before the body.
- How status codes and content types are sent.
- Why local experiments need careful boundaries.

This prepares learners to appreciate what frameworks automate later.

## 📚 Concept Walkthrough

| `http.server` Piece | Meaning | Professional Caution |
|---|---|---|
| `BaseHTTPRequestHandler` | Class you subclass to handle methods | Good for learning, not production routing. |
| `do_GET()` | Method called for GET requests | Keep it small and explicit. |
| `send_response()` | Starts the response status line | Use the right status. |
| `send_header()` | Adds response metadata | Include `Content-Type`. |
| `end_headers()` | Finishes headers | Must happen before body bytes. |
| `wfile.write()` | Writes response bytes | Encode strings before writing. |

The official Python documentation warns that `http.server` is not recommended for production because it only implements basic security checks.

## 💻 Code Example

This local server only binds to `127.0.0.1`, which means it is meant for your machine, not the public internet.

```python
import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


class ExplorerHandler(BaseHTTPRequestHandler):
    server_version = "LocalExplorer/0.1"

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        query = parse_qs(parsed.query, keep_blank_values=True)

        body = {
            "method": "GET",
            "path": parsed.path or "/",
            "query": query,
        }

        self.send_json(HTTPStatus.OK, body)

    def send_json(self, status: HTTPStatus, body: dict[str, object]) -> None:
        encoded = json.dumps(body, indent=2).encode("utf-8")

        self.send_response(status.value)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        return


def run_local_server(port: int = 8000) -> None:
    address = ("127.0.0.1", port)
    with ThreadingHTTPServer(address, ExplorerHandler) as server:
        print(f"Open http://127.0.0.1:{port}/demo?topic=http")
        server.serve_forever()


if __name__ == "__main__":
    run_local_server()
```

This example is intentionally small. It shows the protocol shape without adding persistence, authentication, templates, or deployment.

## 🧪 Local Test Idea

You do not need a browser to test the parsing logic if you separate it from the handler.

```python
from urllib.parse import parse_qs, urlsplit


def describe_target(target: str) -> dict[str, object]:
    parsed = urlsplit(target)
    return {
        "path": parsed.path or "/",
        "query": parse_qs(parsed.query, keep_blank_values=True),
    }


def test_describe_target() -> None:
    result = describe_target("/demo?topic=http&topic=python")
    assert result["path"] == "/demo"
    assert result["query"] == {"topic": ["http", "python"]}
```

Frameworks make testing easier than raw handlers, but the same clean-code principle applies: move decisions into small functions.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Binding learning servers to all interfaces | Exposes experiments on networks | Bind to `127.0.0.1` for local practice. |
| Omitting `Content-Length` | Some clients behave poorly | Send accurate lengths for bodies. |
| Logging raw paths and headers | URLs can contain private data | Redact or disable noisy logs in examples. |
| Treating `http.server` as production-ready | Missing real web hardening | Use it only for learning and local tools. |

## 💡 Reminder

The goal of this local server is understanding, not deployment.

## 🧼 Clean-Code Lens

- Keep handler methods short.
- Move parsing into helper functions.
- Send explicit content types.
- Bind local experiments to loopback addresses.
- Avoid logging secrets or private query values.
- Add tests around pure helper functions.

## 🧪 Practice Tasks

1. Add a `/health` path that returns `{"status": "ok"}`.
2. Return `404` for paths other than `/`, `/demo`, and `/health`.
3. Move target parsing into a helper function and test it.
4. Write a short warning comment explaining why the server is local-only.

## ✅ Knowledge Check

1. Why is `http.server` useful for learning?
2. Why is `http.server` not appropriate as a production web framework?
3. What does `Content-Type` tell a client?
4. Why must response text be encoded before writing to `wfile`?
5. Why should the example bind to `127.0.0.1`?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: path branch, HTTPStatus, helper function, local bind
  WATCH: no public deployment claim and no sensitive logging
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: protocol microscope, basic security only, media type, bytes, loopback
END
```

## 🔗 Resources

- [Python 3.14 `http.server`](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 `http.HTTPStatus`](https://docs.python.org/3.14/library/http.html)
- [Python 3.14 `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- `http.server` is useful for local HTTP exploration.
- It is not a production web server.
- Handlers receive requests and write response bytes.
- Headers must be explicit and completed before the body.
- Testable logic should live outside the raw handler where possible.

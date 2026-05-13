# 04 - Ports, Health Checks, And Local Service Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain container ports and host ports.
- Build a health-check endpoint with the Python standard library.
- Test a local service using an automatically assigned port.
- Keep health responses small and privacy-safe.
- Describe what service readiness means.

## 🧠 Layman Explanation

A port is like a numbered service desk. The app may listen at desk `8000` inside the container, while your laptop maps that desk to a local desk number so your browser or test can reach it.

A health check is a quick "are you awake enough to answer?" request. It should not dump configuration, secrets, stack traces, database contents, or user data. It should answer the minimum status a tool needs to decide whether the service is reachable.

> Mental model: a health check is a pulse check, not a medical record.

## 🌍 Why This Matters

Local service contracts prevent confusion during development and handoff:

| Contract Field | Example | Why It Matters |
|---|---|---|
| Container port | `8000` | The app's internal listening port |
| Host port | `8080` | The machine port a developer opens |
| Health path | `/health` | A standard readiness request |
| Timeout | `2` seconds | Avoids stuck checks |
| Response shape | JSON status | Easy for scripts to parse |

In production, readiness may depend on databases, queues, migrations, and downstream services. In this beginner local service, readiness only means the HTTP process can answer a safe request.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Professional Boundary |
|---|---|---|
| Bind host | Address the server listens on | Containers often bind `0.0.0.0`; tests use `127.0.0.1` |
| Container port | Port inside the container | Documented by `EXPOSE` |
| Host port | Port on the developer machine | Chosen during run or compose config |
| Health endpoint | Status URL | Must not leak secrets |
| Timeout | Maximum wait | Prevents hung automation |

## 💻 Code Example

This test starts a local standard-library HTTP server on port `0`, which asks the operating system for a free test port.

```python
from __future__ import annotations

from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
import json
import unittest


@dataclass(frozen=True)
class HealthPayload:
    service: str
    status: str
    version: str


class HealthHandler(BaseHTTPRequestHandler):
    service_name = "container-health-service"
    service_version = "0.1.0"

    def do_GET(self) -> None:
        if self.path != "/health":
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"not found\n")
            return
        payload = HealthPayload(self.service_name, "ok", self.service_version)
        body = json.dumps(payload.__dict__, sort_keys=True).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def fetch_health(port: int, timeout_seconds: float = 2.0) -> dict[str, str]:
    with urlopen(f"http://127.0.0.1:{port}/health", timeout=timeout_seconds) as response:
        return json.loads(response.read().decode("utf-8"))


class HealthServiceTests(unittest.TestCase):
    def test_health_endpoint_answers_on_ephemeral_port(self) -> None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), HealthHandler)
        port = int(server.server_address[1])
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            payload = fetch_health(port)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["service"], "container-health-service")
        self.assertNotIn("secret", payload)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Consequence | Better Choice |
|---|---|---|
| Testing on a hardcoded busy port | Flaky tests. | Use port `0` for local tests. |
| Returning full config from `/health` | Secret or topology leak. | Return minimal status. |
| Forgetting timeouts | Checks can hang forever. | Set explicit timeouts. |
| Confusing host and container ports | Service appears broken. | Document both numbers. |

## 💡 Reminder

Health checks should be small, fast, bounded, and boring. They are for automation, not for exposing internals.

## 🧼 Clean-Code Lens

- Use `127.0.0.1` for local test servers.
- Use explicit response headers.
- Keep test servers short-lived.
- Shut down background threads in `finally`.
- Keep health payloads stable and parseable.

## 🧪 Practice Tasks

1. Add a `/ready` route that returns the same shape with `"status": "ready"`.
2. Add a test that confirms unknown paths return `404`.
3. Add a `timeout_seconds` parameter validation rule that rejects zero or negative values.

## ✅ Knowledge Check

1. What is the difference between a container port and a host port?
2. Why do tests often use port `0`?
3. Why should health responses avoid secrets?
4. What does a timeout protect against?
5. What does this local health check prove?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: second path branch, JSON body, stable fields
END

TASK 2
BEGIN
  CONSIDER: urllib error or direct handler test, 404 status
END

TASK 3
BEGIN
  CONSIDER: if timeout <= 0, ValueError, test edge case
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: internal listener, laptop mapping, free test port, privacy, bounded wait, HTTP reachability
END
```

## 🔗 Resources

- [Python 3.14 http.server documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 urllib.request documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Docker Docs: Containerize a Python application](https://docs.docker.com/guides/python/containerize/)
- [Docker Docs: Compose file reference](https://docs.docker.com/reference/)

## 🧭 Takeaways

- Ports are explicit service-routing contracts.
- Health checks are minimal status endpoints.
- Local tests should avoid hardcoded port collisions.
- Readiness claims must be honest about what was actually checked.

# 02 - Building A Small Python Service Entrypoint

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a service entrypoint does.
- Build a tiny HTTP response layer with the Python standard library.
- Read environment configuration safely.
- Separate service logic from server startup.
- Test response behavior without opening a real production port.

## 🧠 Layman Explanation

A service entrypoint is the front door of an application. It is the command a container runs when it starts. If the front door is confusing, the container may start in the wrong folder, use the wrong port, crash without a useful message, or expose private configuration.

For a Python service, the entrypoint should be boring and predictable: read configuration, validate it, create the app, start listening, and log enough information for a teammate to understand what happened.

> Mental model: the entrypoint is the service's opening checklist.

## 🌍 Why This Matters

In DevOps work, many container failures are startup failures:

| Failure | Cause | Safer Design |
|---|---|---|
| Service starts on the wrong port | Hidden default or typo | Validate environment values |
| Container exits immediately | Startup command points to wrong module | Use a documented module entrypoint |
| Logs leak secrets | Config printed directly | Redact sensitive values |
| Health endpoint missing | No simple status contract | Add a small `/health` response |

This lesson keeps the service standard-library-only so the container concepts stay visible.

## 📚 Concept Walkthrough

| Component | Responsibility | Test Strategy |
|---|---|---|
| Config reader | Parse environment values | Pass a fake dictionary |
| Response builder | Decide status and body | Call pure function |
| HTTP handler | Adapt HTTP requests to responses | Keep thin |
| Server startup | Bind host and port | Keep behind `main()` |

Separating these pieces lets you test the service contract without launching a real container.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus
import json
import os
import unittest


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str
    host: str
    port: int
    environment: str


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    content_type: str
    body: bytes


def parse_port(value: str) -> int:
    try:
        port = int(value)
    except ValueError as exc:
        raise ValueError("APP_PORT must be an integer") from exc
    if not 1024 <= port <= 65535:
        raise ValueError("APP_PORT must be between 1024 and 65535")
    return port


def load_config(environ: dict[str, str] | None = None) -> ServiceConfig:
    source = os.environ if environ is None else environ
    name = source.get("APP_NAME", "container-health-service").strip()
    environment = source.get("APP_ENV", "local").strip()
    host = source.get("APP_HOST", "0.0.0.0").strip()
    port = parse_port(source.get("APP_PORT", "8000"))
    if not name:
        raise ValueError("APP_NAME cannot be empty")
    if environment not in {"local", "test", "staging", "production"}:
        raise ValueError("APP_ENV must be local, test, staging, or production")
    return ServiceConfig(name, host, port, environment)


def build_response(path: str, config: ServiceConfig) -> Response:
    if path == "/health":
        payload = {
            "status": "ok",
            "service": config.service_name,
            "environment": config.environment,
        }
        return Response(HTTPStatus.OK, "application/json", json.dumps(payload).encode("utf-8"))
    if path == "/":
        message = f"{config.service_name} is running\n"
        return Response(HTTPStatus.OK, "text/plain; charset=utf-8", message.encode("utf-8"))
    return Response(HTTPStatus.NOT_FOUND, "text/plain; charset=utf-8", b"not found\n")


class ServiceEntrypointTests(unittest.TestCase):
    def test_config_reads_safe_defaults(self) -> None:
        config = load_config({})
        self.assertEqual(config.port, 8000)
        self.assertEqual(config.environment, "local")

    def test_invalid_port_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            load_config({"APP_PORT": "80"})

    def test_health_response_has_no_secret_fields(self) -> None:
        config = load_config({"APP_NAME": "orders-api", "APP_ENV": "test", "APP_PORT": "8080"})
        response = build_response("/health", config)
        payload = json.loads(response.body.decode("utf-8"))
        self.assertEqual(response.status, HTTPStatus.OK)
        self.assertEqual(payload["service"], "orders-api")
        self.assertNotIn("token", payload)

    def test_unknown_path_returns_not_found(self) -> None:
        config = load_config({})
        self.assertEqual(build_response("/missing", config).status, HTTPStatus.NOT_FOUND)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Consequence | Better Choice |
|---|---|---|
| Reading `os.environ` inside every function | Hard to test and reason about. | Load config once. |
| Using privileged ports for beginner services | Requires extra permissions. | Use `8000`, `8080`, or another unprivileged port. |
| Printing the whole environment | Can leak secrets. | Print only redacted, selected fields. |
| Mixing HTTP logic with startup code | Tests need real sockets. | Keep response logic pure. |

## 💡 Reminder

The service entrypoint should make startup boring: validate config, expose a small contract, and avoid surprise side effects.

## 🧼 Clean-Code Lens

- Pass environment data as a dictionary in tests.
- Use dataclasses for configuration records.
- Keep request routing simple and explicit.
- Keep `/health` small and free of private data.
- Raise clear startup errors before opening a port.

## 🧪 Practice Tasks

1. Add an `/info` response that returns the service name but not the host.
2. Add validation that rejects empty `APP_HOST`.
3. Write a test for a staging environment health response.

## ✅ Knowledge Check

1. What is a service entrypoint?
2. Why should configuration be validated before startup?
3. Why should `/health` avoid secrets?
4. Why is pure response logic easier to test?
5. What makes a port "privileged" in many operating systems?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: path branch, JSON body, selected public fields
END

TASK 2
BEGIN
  CONSIDER: strip, empty string, ValueError before return
END

TASK 3
BEGIN
  CONSIDER: fake environ, APP_ENV staging, health payload
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: startup command, fail fast, private data, pure function, ports below 1024
END
```

## 🔗 Resources

- [Python 3.14 http.server documentation](https://docs.python.org/3.14/library/http.server.html)
- [Python 3.14 os documentation](https://docs.python.org/3.14/library/os.html)
- [Python 3.14 json documentation](https://docs.python.org/3.14/library/json.html)
- [Docker Docs: Containerize a Python application](https://docs.docker.com/guides/python/containerize/)

## 🧭 Takeaways

- A container entrypoint should be explicit and testable.
- Environment configuration needs validation and redaction.
- A health endpoint is a service contract, not a debugging dump.
- Pure functions let you test service behavior before container work begins.

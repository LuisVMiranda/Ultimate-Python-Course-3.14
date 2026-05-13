# Deployable Web Service Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a deployable Python web service package.
- Combine configuration, logging, health checks, and validation.
- Explain what remains educational versus production-ready.
- Build a small status API with safe operational boundaries.
- Present deployment readiness as portfolio evidence.

## 🧠 Layman Explanation

This capstone turns a small web app into a handoff-ready service. It is like packaging a tool with instructions, labels, safety checks, and a test button. The tool is still small, but another person can understand how to run it and how to tell whether it is healthy.

> Key mental model: deployable means repeatable, observable, configurable, and safe enough to operate.

The capstone is not a cloud tutorial. It is a deployment-readiness tutorial.

## 🌍 Why This Matters

Backend jobs often involve maintaining services after they are written. A developer who can explain config, logs, health checks, tests, startup behavior, and release validation is more useful than a developer who can only write route handlers.

This project gives learners a portfolio artifact that says: "I know what changes when code becomes a service."

## 📚 Concept Walkthrough

| Capstone File | Responsibility |
|---|---|
| `status_service/config.py` | Load and validate environment-based settings. |
| `status_service/logging_setup.py` | Configure JSON logging once at startup. |
| `status_service/health.py` | Provide liveness and readiness behavior. |
| `status_service/app.py` | Route requests to handlers. |
| `status_service/__main__.py` | Start the local service from `python -m status_service`. |
| `tools/validate_release.py` | Run local deployment-readiness checks. |
| `tests/` | Prove config, logging, health, and routing contracts. |

For learning, this capstone may use `wsgiref.simple_server` locally. In production, teams normally use a production-grade WSGI or ASGI server behind a reverse proxy or platform router.

## 💻 Code Example

This compact version shows the service shape in one file. A portfolio project should split it into modules.

```python
from dataclasses import dataclass
from http import HTTPStatus
from wsgiref.simple_server import make_server
import json
import logging
import os


@dataclass(frozen=True)
class Config:
    host: str
    port: int
    environment: str
    secret_key_present: bool


def load_config(env: dict[str, str]) -> Config:
    port = int(env.get("APP_PORT", "8000"))
    if not 1 <= port <= 65535:
        raise ValueError("APP_PORT must be between 1 and 65535")

    environment = env.get("APP_ENV", "local")
    if environment not in {"local", "test", "staging", "production"}:
        raise ValueError("APP_ENV is invalid")

    secret_key_present = len(env.get("APP_SECRET_KEY", "")) >= 32
    if environment != "local" and not secret_key_present:
        raise ValueError("APP_SECRET_KEY is required outside local development")

    return Config(
        host=env.get("APP_HOST", "127.0.0.1"),
        port=port,
        environment=environment,
        secret_key_present=secret_key_present,
    )


def configure_logger() -> logging.Logger:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
    return logging.getLogger("status_service")


def json_response(start_response, status: HTTPStatus, payload: dict[str, object]) -> list[bytes]:
    body = json.dumps(payload).encode("utf-8")
    headers = [("Content-Type", "application/json"), ("Content-Length", str(len(body)))]
    start_response(f"{status.value} {status.phrase}", headers)
    return [body]


def create_app(config: Config, logger: logging.Logger):
    def app(environ, start_response):
        path = environ.get("PATH_INFO", "/")

        if path == "/health/live":
            logger.info("liveness check")
            return json_response(start_response, HTTPStatus.OK, {"data": {"status": "alive"}})

        if path == "/health/ready":
            status = HTTPStatus.OK if config.secret_key_present or config.environment == "local" else HTTPStatus.SERVICE_UNAVAILABLE
            body_status = "ready" if status == HTTPStatus.OK else "not_ready"
            logger.info("readiness check")
            return json_response(start_response, status, {"data": {"status": body_status}})

        if path == "/":
            return json_response(start_response, HTTPStatus.OK, {"data": {"service": "status-api"}})

        return json_response(start_response, HTTPStatus.NOT_FOUND, {"error": {"code": "not_found"}})

    return app


def main() -> int:
    config = load_config(dict(os.environ))
    logger = configure_logger()
    app = create_app(config, logger)

    logger.info("starting service on %s:%s", config.host, config.port)
    with make_server(config.host, config.port, app) as server:
        server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

The example is intentionally small. The professional skill is the structure around the service: config, logs, health, tests, and validation.

## ⚠️ Common Mistakes

- Calling the capstone production-ready because it starts locally.
- Using `wsgiref.simple_server` as a production deployment server.
- Forgetting tests for invalid config and health responses.
- Logging the secret key to prove it loaded.
- Leaving startup, validation, and rollback instructions undocumented.

## 💡 Reminder

The capstone's value is not the number of endpoints. Its value is operational discipline.

## 🧼 Clean-Code Lens

- Split config, logging, health, app routing, and startup into separate modules.
- Keep handlers small and response shapes stable.
- Validate settings before binding a port.
- Keep health checks safe and deterministic.
- Write a README that another developer can actually run.

## 🧪 Practice Tasks

1. Create the capstone folder structure from the walkthrough.
2. Implement `Config` loading with tests for missing secret and invalid port.
3. Implement `/health/live` and `/health/ready` with contract tests.
4. Add JSON logging or a documented logging format.
5. Add `tools/validate_release.py` that runs config, health, and test checks.
6. Write a README section with local startup, required environment variables, validation command, and known production gaps.

## ✅ Knowledge Check

1. What does deployable mean in this capstone?
2. Why should the capstone split startup from request handling?
3. Why is `wsgiref.simple_server` acceptable for learning but not production hosting?
4. What should readiness prove before traffic is sent?
5. What portfolio evidence should the final capstone show?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: config module, health module, app factory, tests, validation command, README
  WATCH: production-server claim, secret logging, untested startup failure
END

KNOWLEDGE CHECK
BEGIN
  USE: repeatable and observable, testable app factory, reference server limit, config and dependency readiness, run evidence
END
```

## 🔗 Resources

- [Official Python `wsgiref` documentation](https://docs.python.org/3.14/library/wsgiref.html)
- [Official Python `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Deployment readiness is a set of habits learners can practice locally.
- Configuration, logs, health, and validation are part of backend engineering.
- Educational servers are useful for learning boundaries, not production hosting.
- A strong capstone explains both what works and what production would still require.

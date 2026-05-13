# Production Logging and Error Reporting

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why print debugging is not enough after deployment.
- Configure a named logger for a web service.
- Write structured JSON logs with safe fields.
- Include request IDs without logging private data.
- Separate expected client errors from unexpected server errors.

## 🧠 Layman Explanation

Logs are the service's work diary. When something goes wrong after deployment, you usually cannot sit beside the user and watch the screen. You need the app to leave useful notes about what happened.

> Key mental model: logs should explain events, not expose secrets.

Good logs help answer: What route was called? Did validation fail? Was the database unavailable? How long did the request take? Which request ID ties related events together?

## 🌍 Why This Matters

Professional teams debug deployed systems through logs, metrics, traces, error reports, and alerts. Beginners often use `print()` because it is simple, but `print()` does not provide levels, names, handlers, formatting, filtering, or consistent structure.

Python's `logging` module gives you a standard way to emit events. The important skill is deciding what to log and what never to log.

## 📚 Concept Walkthrough

| Log Concept | Meaning | Web Example |
|---|---|---|
| Logger name | Where the event came from. | `status_service.handlers` |
| Level | Severity of the event. | `INFO` for request completed, `ERROR` for unexpected exception. |
| Handler | Destination for records. | Console in local deployment, collector in production. |
| Formatter | Shape of each record. | JSON fields for timestamp, level, message, request ID. |
| Context | Extra safe facts. | route, method, status, duration. |
| Redaction | Removing sensitive data. | Do not log cookies, tokens, passwords, raw bodies. |

Use logs for operational facts. Use tests for proof. Use user-facing responses for clients.

## 💻 Code Example

This example creates JSON logs that are readable by humans and easy for log tools to search.

```python
from dataclasses import dataclass
from http import HTTPStatus
import json
import logging
import time
import uuid


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", ""),
            "route": getattr(record, "route", ""),
            "status": getattr(record, "status", ""),
            "duration_ms": getattr(record, "duration_ms", ""),
        }
        return json.dumps(payload, sort_keys=True)


def configure_logging(level: str) -> logging.Logger:
    logger = logging.getLogger("status_service")
    logger.setLevel(level)
    logger.handlers.clear()

    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.propagate = False
    return logger


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    payload: dict[str, object]


def handle_status() -> Response:
    return Response(HTTPStatus.OK, {"data": {"status": "ok"}})


def serve_request(route: str, logger: logging.Logger) -> Response:
    request_id = uuid.uuid4().hex
    started = time.perf_counter()

    try:
        if route != "/status":
            return Response(HTTPStatus.NOT_FOUND, {"error": {"code": "not_found"}})
        return handle_status()
    except Exception:
        logger.exception("unexpected request failure", extra={"request_id": request_id, "route": route})
        return Response(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": {"code": "internal_error"}})
    finally:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        logger.info(
            "request completed",
            extra={
                "request_id": request_id,
                "route": route,
                "status": "complete",
                "duration_ms": duration_ms,
            },
        )


if __name__ == "__main__":
    app_logger = configure_logging("INFO")
    response = serve_request("/status", app_logger)
    print(response.status, response.payload)
```

The log includes route and timing. It does not include cookies, authorization headers, raw request bodies, or secret values.

## ⚠️ Common Mistakes

- Logging passwords, session cookies, tokens, or full request bodies.
- Using `print()` for events that need levels and structure.
- Catching every exception and logging only `"something went wrong"`.
- Returning internal exception text to clients.
- Adding multiple handlers accidentally and duplicating every log line.

## 💡 Reminder

Logs are for operators. Responses are for clients. Secrets belong in neither.

## 🧼 Clean-Code Lens

- Create loggers with `logging.getLogger(__name__)` or a clear service name.
- Configure logging at startup, not inside every handler.
- Use `logger.exception()` only inside exception handling.
- Add request IDs so related events can be traced.
- Log stable error codes, not private raw input.

## 🧪 Practice Tasks

1. Add `method` to the JSON log payload.
2. Change `serve_request()` so `404` responses log status code `404`.
3. Add a safe `client_error` log for validation failures.
4. Write a redaction checklist for request fields.
5. Explain why the client should receive `internal_error` instead of the exception message.

## ✅ Knowledge Check

1. Why is `logging` better than `print()` for deployed services?
2. What is a request ID?
3. Name three values that should not appear in logs.
4. Why should logging be configured at startup?
5. What is the difference between logging an exception and returning an error response?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: method field, status code field, validation branch, sensitive headers, generic client error
  WATCH: duplicate handlers, raw body logging, exception leakage
END

KNOWLEDGE CHECK
BEGIN
  USE: levels and handlers, correlation, tokens and cookies, single config boundary, operator versus client
END
```

## 🔗 Resources

- [Official Python `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python Logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Deployed apps need structured operational evidence.
- Logs should be useful without exposing sensitive data.
- Request IDs connect events across a request.
- Unexpected errors should be logged internally and returned safely.

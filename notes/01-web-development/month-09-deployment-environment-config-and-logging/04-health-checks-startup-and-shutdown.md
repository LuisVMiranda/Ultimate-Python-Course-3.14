# Health Checks, Startup, and Shutdown

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain liveness and readiness checks.
- Validate startup dependencies before serving traffic.
- Write safe health-check responses.
- Understand graceful shutdown at a beginner level.
- Avoid health endpoints that leak private details.

## 🧠 Layman Explanation

A health check is like asking a store two questions. First: "Are the lights on?" Second: "Can you actually serve customers right now?" A store may have power but no cashier, no payment system, or no inventory.

> Key mental model: liveness asks "is the process alive?"; readiness asks "should this process receive real traffic?"

Both checks matter because deployment platforms often use them to decide whether to restart a process or send users to it.

## 🌍 Why This Matters

A web service can start successfully and still be unable to do useful work. Maybe the database file is missing, the data directory is not writable, or a required secret was not provided.

Good startup checks catch these problems early. Good health checks report status without exposing secrets, stack traces, filesystem layouts, or database contents.

## 📚 Concept Walkthrough

| Check | Question | Should It Be Deep? | Example Response |
|---|---|---|---|
| Liveness | Is the process running? | No. Keep it cheap. | `{"status": "alive"}` |
| Readiness | Can the service handle traffic? | Yes, but bounded. | `{"status": "ready"}` |
| Startup validation | Can required config and paths work? | Yes, before serving. | Raise a clear startup error. |
| Shutdown | Can the process stop cleanly? | Best effort. | Stop accepting work, close resources. |

Health checks should be fast, deterministic, and safe to call often.

## 💻 Code Example

This example separates liveness from readiness and avoids leaking internal paths in the response.

```python
from dataclasses import dataclass
from http import HTTPStatus
from pathlib import Path


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    payload: dict[str, object]


@dataclass(frozen=True)
class ServiceState:
    data_dir: Path
    secret_key_present: bool
    shutting_down: bool = False


def check_data_dir(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
        probe = path / ".write-check"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
    except OSError:
        return False
    return True


def liveness_handler() -> Response:
    return Response(HTTPStatus.OK, {"data": {"status": "alive"}})


def readiness_handler(state: ServiceState) -> Response:
    if state.shutting_down:
        return Response(HTTPStatus.SERVICE_UNAVAILABLE, {"data": {"status": "shutting_down"}})

    if not state.secret_key_present:
        return Response(HTTPStatus.SERVICE_UNAVAILABLE, {"data": {"status": "not_ready"}})

    if not check_data_dir(state.data_dir):
        return Response(HTTPStatus.SERVICE_UNAVAILABLE, {"data": {"status": "not_ready"}})

    return Response(HTTPStatus.OK, {"data": {"status": "ready"}})


if __name__ == "__main__":
    state = ServiceState(data_dir=Path.cwd(), secret_key_present=True)
    print(liveness_handler())
    print(readiness_handler(state))
```

The readiness response does not reveal the exact directory or secret name. Operators can learn more from private logs.

## ⚠️ Common Mistakes

- Making `/health/live` run database queries or slow network calls.
- Returning secret values or internal paths from health endpoints.
- Reporting ready before required storage or secrets are checked.
- Treating shutdown as instant while background work is still writing.
- Letting health checks mutate important production data.

## 💡 Reminder

Health endpoints are public-facing operational signals. Keep them honest, cheap, and safe.

## 🧼 Clean-Code Lens

- Keep liveness simple.
- Keep readiness bounded and dependency-aware.
- Put detailed failure reasons in protected logs, not public responses.
- Use small probe files only in safe directories owned by the app.
- Design shutdown so new work stops before resources close.

## 🧪 Practice Tasks

1. Add a database-file existence check to readiness.
2. Add a `maintenance_mode` flag that makes readiness return unavailable.
3. Write a test for liveness that never touches the filesystem.
4. Write a test for readiness with a missing secret.
5. Explain what should happen to readiness during shutdown.

## ✅ Knowledge Check

1. What is the difference between liveness and readiness?
2. Why should liveness be cheap?
3. Why should health responses avoid detailed internal errors?
4. What is startup validation?
5. Why does shutdown matter for background jobs or file writes?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: path exists, maintenance flag, no dependency in liveness, secret false, service unavailable
  WATCH: leaking path, slow health check, writing real user data
END

KNOWLEDGE CHECK
BEGIN
  USE: alive versus traffic-ready, frequent checks, safe public signal, fail before serving, stop new work first
END
```

## 🔗 Resources

- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Liveness and readiness answer different operational questions.
- Startup validation catches deployment mistakes before users do.
- Health endpoints should be safe to expose and cheap to call.
- Shutdown should protect in-progress work when possible.

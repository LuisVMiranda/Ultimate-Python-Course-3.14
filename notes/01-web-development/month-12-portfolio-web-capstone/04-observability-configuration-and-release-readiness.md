# Observability, Configuration, and Release Readiness

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Add configuration without hardcoding environment-specific values.
- Write useful logs that avoid exposing secrets and private data.
- Define a small release checklist for a capstone backend.
- Add smoke checks that prove the app can start and answer basic requests.
- Explain the difference between a learning build and a production release.

## 🧠 Layman Explanation

Running a backend without logs and configuration is like driving at night without a dashboard. You may move forward, but you cannot see speed, fuel, warning lights, or where a problem started.

> Key mental model: release readiness is evidence that the app can be started, configured, observed, tested, and explained.

A capstone does not need enterprise tooling. It does need visible care: settings, logs, tests, and a checklist.

## 🌍 Why This Matters

Professional web services must behave differently in local development, testing, staging, and production. Secrets must not be hardcoded. Logs should help debugging without leaking user data. Release notes should say what changed and what was verified.

For a portfolio, this is a strong signal. Many beginner projects stop at "run this file." A better project says how to configure, verify, and operate the app responsibly.

## 📚 Concept Walkthrough

| Readiness Area | Beginner Version | Professional Direction |
|---|---|---|
| Configuration | Environment variables with defaults | Secret manager and deployment config |
| Logging | Structured messages without private values | Centralized logs with retention policy |
| Health check | Local startup and basic response test | Load balancer health and readiness probes |
| Release checklist | Manual verification notes | CI pipeline, approvals, rollback plan |
| Performance budget | Simple response-time target | Monitoring, profiling, capacity planning |

Use runtime settings for values that may change between environments:

| Setting | Example | Safety Concern |
|---|---|---|
| `APP_ENV` | `development` | Avoid enabling debug behavior in public |
| `DATABASE_PATH` | `data/app.db` | Do not write to unexpected paths |
| `SESSION_SECRET` | from environment | Never commit real secrets |
| `LOG_LEVEL` | `INFO` | Avoid noisy private details |

## 💻 Code Example

This example loads settings and creates a logger that records safe operational events.

```python
from dataclasses import dataclass
import logging
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    app_env: str
    database_path: Path
    log_level: str
    session_secret: str


def load_settings(environment: dict[str, str]) -> Settings:
    secret = environment.get("SESSION_SECRET", "")
    if len(secret) < 16:
        raise ValueError("SESSION_SECRET must be at least 16 characters.")

    return Settings(
        app_env=environment.get("APP_ENV", "development"),
        database_path=Path(environment.get("DATABASE_PATH", "data/app.db")),
        log_level=environment.get("LOG_LEVEL", "INFO"),
        session_secret=secret,
    )


def configure_logging(level_name: str) -> logging.Logger:
    level = getattr(logging, level_name.upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    return logging.getLogger("portfolio_backend")


def record_startup(settings: Settings, logger: logging.Logger) -> None:
    logger.info(
        "application startup app_env=%s database_path=%s",
        settings.app_env,
        settings.database_path,
    )


def main() -> None:
    settings = load_settings(os.environ)
    logger = configure_logging(settings.log_level)
    record_startup(settings, logger)


if __name__ == "__main__":
    main()
```

The startup log records environment and database path, but not the session secret. That distinction is part of professional logging.

## ⚠️ Common Mistakes

- Committing fake production secrets and later replacing them badly.
- Logging tokens, passwords, cookies, private notes, or full request bodies.
- Using debug behavior in a public demo.
- Shipping without a documented verification checklist.
- Treating local smoke tests as full production monitoring.
- Forgetting that performance claims need measurement.

## 💡 Reminder

Configuration controls behavior. Logs explain behavior. Release checklists prove what was checked.

## 🧼 Clean-Code Lens

- Keep settings in one small object.
- Validate required settings at startup.
- Log events with stable names and safe fields.
- Avoid logging raw user input.
- Write smoke checks that do not require private credentials.
- Include production caveats beside release instructions.

## 🧪 Practice Tasks

1. Add a `Settings` object to your capstone.
2. Load database path, app environment, log level, and one secret from environment variables.
3. Reject missing or weak secrets at startup.
4. Add safe startup logging.
5. Write a release checklist with at least six verification items.
6. Add one smoke check that confirms the app can answer a health route.

## ✅ Knowledge Check

1. Why should secrets come from the environment instead of source code?
2. What makes a log message useful but safe?
3. What should a release checklist prove?
4. Why is a local smoke check not the same as production monitoring?
5. When should a performance claim be removed or rewritten?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: source control, rotation, deployment separation
  CONSIDER: event name, safe identifiers, no raw secrets or private bodies
  CONSIDER: tests run, config checked, migrations applied, known limits
  CONSIDER: local proof versus continuous production visibility
  WATCH: no measurement, unclear workload, misleading wording
END
```

## 🔗 Resources

- [Official Python documentation: logging](https://docs.python.org/3.14/library/logging.html)
- [Official Python documentation: os.environ](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Twelve-Factor App: Config](https://12factor.net/config)

## 🧭 Takeaways

- Release readiness is a set of concrete checks, not a feeling.
- Safe logs help debugging without creating privacy incidents.
- A portfolio app should clearly separate learning infrastructure from production infrastructure.

# Validation, Defaults, And Fail-Fast Startup

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Validate configuration before a service starts.
- Distinguish safe defaults from required values.
- Return clear startup errors without leaking secrets.
- Explain fail-fast behavior in operational terms.
- Build small tests around invalid configuration.

## 🧠 Layman Explanation

Fail-fast startup means the program checks its setup before opening for business. If something important is missing or unsafe, it refuses to start and explains the problem.

That may sound strict, but it is kinder than letting a broken service accept traffic and fail halfway through real work.

> Key mental model: a service should check its seatbelt before driving onto the road.

## 🌍 Why This Matters

In production, a bad setting can cause data loss, downtime, privacy leaks, or confusing incident response. A service with a missing database URL, invalid timeout, unsafe debug flag, or absent secret should stop early.

DevOps engineers care about fail-fast startup because it creates clean evidence. A deployment either starts with valid configuration or reports exactly what must be fixed.

## 📚 Concept Walkthrough

| Validation Rule | Reason | Example Failure |
|---|---|---|
| Required value present | Cannot safely guess it | missing `APP_SECRET_NAME` |
| Range check | Avoid impossible runtime behavior | port `70000` |
| Choice check | Avoid unsupported modes | log level `LOUD` |
| Environment policy | Prevent unsafe deployment | `debug=True` in production |
| Redacted errors | Avoid leaks during failure | say secret missing, not secret value |

Defaults are not always bad:

| Setting | Safe Default? | Why |
|---|---|---|
| Local timeout | Often yes | bounded and low risk |
| Log level | Often yes | can start with `INFO` |
| Production secret | No | must come from protected source |
| Public URL | Usually no in production | affects real users and callbacks |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


ALLOWED_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}


@dataclass(frozen=True)
class StartupConfig:
    environment: str
    port: int
    log_level: str
    debug: bool
    secret_name: str | None


def validate_startup(config: StartupConfig) -> list[str]:
    errors: list[str] = []
    if config.environment not in {"local", "ci", "staging", "production"}:
        errors.append("environment must be local, ci, staging, or production")
    if not 1 <= config.port <= 65535:
        errors.append("port must be between 1 and 65535")
    if config.log_level.upper() not in ALLOWED_LOG_LEVELS:
        errors.append("log_level must be DEBUG, INFO, WARNING, or ERROR")
    if config.environment == "production" and config.debug:
        errors.append("debug must be false in production")
    if config.environment != "local" and not config.secret_name:
        errors.append("secret_name is required outside local development")
    return errors


def startup_status(config: StartupConfig) -> str:
    errors = validate_startup(config)
    if errors:
        return "BLOCKED:\n" + "\n".join(f"- {error}" for error in errors)
    return "READY"


if __name__ == "__main__":
    broken = StartupConfig(
        environment="production",
        port=70000,
        log_level="LOUD",
        debug=True,
        secret_name=None,
    )
    print(startup_status(broken))
```

The error messages name the broken rules. They do not print secret values, file contents, or full environment dumps.

## ⚠️ Common Mistakes

- Using defaults for required production settings.
- Starting the service and hoping the first request reveals the problem.
- Printing a secret value to prove that it was loaded.
- Combining validation with network startup so tests become slow and fragile.
- Writing vague errors like `invalid config` with no field name.

## 💡 Reminder

Fail-fast startup is not pessimism. It is operational clarity.

## 🧼 Clean-Code Lens

- Keep validators pure: input config, output errors.
- Use small choice sets for known modes and log levels.
- Check production policies explicitly.
- Keep secret existence checks separate from secret value printing.
- Test invalid cases as carefully as valid cases.

## 🧪 Practice Tasks

1. Add a `timeout_seconds` field and reject values less than or equal to zero.
2. Add a `public_base_url` field that is required in staging and production.
3. Add a test case where `production + debug=True` is blocked.
4. Improve one error message so an operator knows which variable to set.
5. Explain why validation should happen before real network startup.

## ✅ Knowledge Check

1. What does fail-fast startup mean?
2. Why is a missing production secret different from a missing local timeout?
3. Why should validation errors avoid printing secret values?
4. Why are pure validators easier to test?
5. What operational problem can vague startup errors create?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: required values, range checks, choice checks, production policy
  WATCH: secret printing, vague errors, late failure
  REVIEW: pure validator, clear field names, startup before traffic
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 exceptions documentation](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Configuration should be validated before a service starts real work.
- Safe defaults are useful, but production-critical values must be explicit.
- Good startup errors help operators fix the deployment without exposing private data.

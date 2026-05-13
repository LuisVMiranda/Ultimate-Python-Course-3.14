# Reading Environment Variables Without Leaking Secrets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read selected environment variables safely.
- Convert environment strings into typed values.
- Redact secret-like values before logging or reporting.
- Explain why dumping all environment variables is dangerous.
- Test environment parsing with a plain dictionary.

## 🧠 Layman Explanation

An environment variable is a label attached to the running process. It is like a sticky note the operating system hands to your program when it starts.

Those sticky notes are useful, but some contain private access. A program should read only the notes it needs and should not photograph the whole wall.

> Key mental model: read environment variables like borrowed keys, not public notes.

## 🌍 Why This Matters

Many deployment systems pass configuration through environment variables. CI systems, containers, process managers, and cloud platforms often use them for flags, modes, URLs, regions, and secret references.

The professional habit is selective reading. Never print the full environment to debug one missing value. Environment dumps often include tokens, passwords, internal paths, account identifiers, and deployment metadata.

## 📚 Concept Walkthrough

| Environment Habit | Why It Helps | Example |
|---|---|---|
| Select known names | Avoids accidental leaks | read `APP_PORT`, not everything |
| Convert near the boundary | Catches bad values early | `"8080"` becomes `8080` |
| Redact before reporting | Protects logs and tickets | `API_TOKEN=<redacted>` |
| Inject a mapping in tests | Avoids changing the real process | pass `{"APP_PORT": "8080"}` |

Common value types:

| Type Needed | Raw Environment Value | Conversion Rule |
|---|---|---|
| Boolean | `true`, `false`, `1`, `0` | accept a small known vocabulary |
| Integer | `8080` | reject non-digits and invalid ranges |
| Float | `2.5` | reject zero or negative timeouts |
| String | `inventory-api` | strip whitespace and reject empty values |

## 💻 Code Example

```python
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping


SENSITIVE_WORDS = ("TOKEN", "SECRET", "PASSWORD", "KEY", "CREDENTIAL")


@dataclass(frozen=True)
class EnvConfig:
    service_name: str
    port: int
    debug: bool
    api_token: str | None


def parse_bool(raw: str, name: str) -> bool:
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean-like value")


def parse_port(raw: str) -> int:
    port = int(raw)
    if not 1 <= port <= 65535:
        raise ValueError("APP_PORT must be between 1 and 65535")
    return port


def load_from_environment(env: Mapping[str, str]) -> EnvConfig:
    return EnvConfig(
        service_name=env.get("APP_SERVICE_NAME", "inventory-api").strip() or "inventory-api",
        port=parse_port(env.get("APP_PORT", "8080")),
        debug=parse_bool(env.get("APP_DEBUG", "false"), "APP_DEBUG"),
        api_token=env.get("APP_API_TOKEN"),
    )


def redact_environment(name: str, value: str | None) -> str:
    if value is None:
        return "<missing>"
    if any(word in name.upper() for word in SENSITIVE_WORDS):
        return "<redacted>"
    return value


def startup_report(config: EnvConfig) -> dict[str, str]:
    return {
        "service_name": config.service_name,
        "port": str(config.port),
        "debug": str(config.debug),
        "api_token": redact_environment("APP_API_TOKEN", config.api_token),
    }


if __name__ == "__main__":
    config = load_from_environment(os.environ)
    for key, value in startup_report(config).items():
        print(f"{key}: {value}")
```

The code accepts `os.environ` in real use, but the parser only needs a `Mapping[str, str]`. That keeps tests simple and avoids modifying the real process environment.

## ⚠️ Common Mistakes

- Calling `print(os.environ)` while troubleshooting.
- Treating `"false"` as truthy because every non-empty string is truthy in Python.
- Accepting invalid ports and letting the server fail later.
- Logging token prefixes because they seem "short enough."
- Reading environment variables deep inside business logic instead of at startup.

## 💡 Reminder

Environment variables are process input. Validate and redact them like any other input.

## 🧼 Clean-Code Lens

- Keep conversion helpers small and named after the rule.
- Pass a mapping into parsing functions for testability.
- Keep redaction centralized.
- Fail with a message that names the broken variable.
- Avoid reading `os.environ` from many unrelated functions.

## 🧪 Practice Tasks

1. Add `APP_TIMEOUT_SECONDS` with a positive float validation rule.
2. Add a test dictionary where `APP_DEBUG=false` becomes `False`.
3. Add a check that rejects `APP_PORT=99999`.
4. Add `APP_REGION` with a default of `local`.
5. Explain why `APP_API_TOKEN` should appear as `<redacted>` in a report.

## ✅ Knowledge Check

1. Why are environment variables always parsed from strings?
2. Why is `bool("false")` the wrong conversion for a boolean setting?
3. Why should the code read selected environment variable names instead of dumping all names?
4. Why does `load_from_environment()` accept a mapping instead of directly using `os.environ`?
5. What makes a token value unsafe to print even in a local log?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: selected names, string conversion, port range, redaction
  WATCH: bool string trap, full environment dumps, scattered os.environ reads
  REVIEW: mapping injection and startup-only parsing
END
```

## 🔗 Resources

- [Official Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python 3.14 `os.getenv` documentation](https://docs.python.org/3.14/library/os.html#os.getenv)
- [Official Python 3.14 `unittest.mock.patch.dict` documentation](https://docs.python.org/3.14/library/unittest.mock.html#patch-dict)

## 🧭 Takeaways

- Read only the environment values your program needs.
- Convert strings into typed configuration before startup continues.
- Redaction is part of the configuration contract, not an optional logging detail.

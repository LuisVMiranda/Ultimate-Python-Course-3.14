# 03 - Environment Variables and Secret Provider Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what environment variables can and cannot protect.
- Load required runtime configuration without logging secret values.
- Separate configuration names from sensitive values.
- Design a small boundary around a fictional secret provider.
- Identify failure messages that are useful but not leaky.

## 🧠 Layman Explanation

An environment variable is a note handed to a program when it starts. It can keep a secret out of source code, but it is not magic. The program, process supervisor, shell, CI job, crash report, or debug print may still expose it.

A secret provider is a safer place to fetch sensitive values, such as a cloud secret manager or internal vault. In beginner exercises, you can model that provider with an injected dictionary so you learn the boundary without connecting to a real service.

> Mental model: environment variables are delivery paths, not vaults.

## 🌍 Why This Matters

Many Python services read settings from `os.environ`: database URLs, API keys, feature flags, allowed hosts, and deployment names. Teams like this pattern because it separates code from deployment configuration. The professional version adds validation, redaction, least privilege, and clear startup errors.

In real jobs, you will often debug "the app cannot start" without being allowed to see the raw secret. Your code should support that workflow.

## 📚 Concept Walkthrough

| Item | Safe Use | Risk |
|---|---|---|
| Environment variable name | Good for required setting checks | Names can reveal vendor or purpose |
| Environment variable value | Needed by the app at runtime | Must not be logged or written to reports |
| Secret provider | Centralizes storage, audit, and rotation | Needs least-privilege client access |
| Startup validation | Fails fast when config is missing | Error must not print raw secret values |
| Redacted summary | Helps operators debug safely | Redaction must be applied before output |

The safest beginner pattern is dependency injection: pass a mapping into your loader. That makes the code testable without using your actual shell environment.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


REQUIRED_SETTINGS = ("BILLING_API_KEY", "DATABASE_URL", "WEBHOOK_SIGNING_SECRET")


@dataclass(frozen=True)
class ConfigReport:
    configured: tuple[str, ...]
    missing: tuple[str, ...]
    warnings: tuple[str, ...]


def looks_placeholder(value: str) -> bool:
    lowered = value.lower()
    return lowered in {"", "change-me", "todo", "example"} or "placeholder" in lowered


def summarize_config(environment: Mapping[str, str]) -> ConfigReport:
    configured: list[str] = []
    missing: list[str] = []
    warnings: list[str] = []

    for name in REQUIRED_SETTINGS:
        value = environment.get(name)
        if value is None:
            missing.append(name)
            continue
        configured.append(name)
        if looks_placeholder(value):
            warnings.append(f"{name}: placeholder-like value needs replacement")
        if len(value) < 12:
            warnings.append(f"{name}: value length is suspiciously short")

    return ConfigReport(tuple(configured), tuple(missing), tuple(warnings))


class TrainingSecretProvider:
    def __init__(self, values: Mapping[str, str]) -> None:
        self._values = dict(values)

    def fetch(self, name: str) -> str:
        if name not in REQUIRED_SETTINGS:
            raise PermissionError("secret name is outside this training provider scope")
        if name not in self._values:
            raise KeyError(f"{name} is not configured")
        return self._values[name]


def main() -> None:
    environment = {
        "BILLING_API_KEY": "billing_live_123456",
        "DATABASE_URL": "postgres://service-account@example.internal/app",
        "WEBHOOK_SIGNING_SECRET": "change-me",
    }
    report = summarize_config(environment)
    print({"configured": report.configured, "missing": report.missing, "warnings": report.warnings})
    provider = TrainingSecretProvider(environment)
    secret_value = provider.fetch("BILLING_API_KEY")
    print(f"Fetched BILLING_API_KEY with length {len(secret_value)}; raw value not printed.")


if __name__ == "__main__":
    main()
```

This example reports names, counts, and warnings. It intentionally avoids printing the raw values.

## ⚠️ Common Mistakes

- Printing all environment variables during debugging.
- Using `.env` files with real production credentials in a repository.
- Treating "present" as "safe" without checking placeholder values, owner, and rotation.
- Letting one automation token fetch every secret in a secret manager.
- Returning raw secret values in exceptions.

## 💡 Reminder

The app may need a secret value, but the report almost never does.

## 🧼 Clean-Code Lens

- Pass environment mappings into functions for testability.
- Keep provider access narrow and explicit.
- Validate required names at startup.
- Use redacted summaries for diagnostics.
- Make failure messages actionable without including secret values.

## 🧪 Practice Tasks

1. Add `PAYMENT_PROVIDER_ENDPOINT` as a non-secret required setting and explain how its reporting differs from an API key.
2. Change the provider so each caller gets only an allowlisted subset of secret names.
3. Write a warning for values that start with `sk_test_` in a production environment.
4. Create two failure messages: one for missing config and one for unauthorized secret name access.
5. Explain why tests should inject a dictionary instead of reading your real `os.environ`.

## ✅ Knowledge Check

1. Why are environment variables delivery paths rather than vaults?
2. What should a startup config report include instead of raw values?
3. Why is dependency injection useful for config loaders?
4. What can go wrong if one token can fetch every secret?
5. Why should exceptions avoid raw secret values?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: process environment, logs, inheritance, debug dumps
END

QUESTION 2
BEGIN
  CONSIDER: names, missing list, configured list, redacted warnings
END

QUESTION 3
BEGIN
  CONSIDER: deterministic tests, no shell dependency, fake provider
END

QUESTION 4
BEGIN
  CONSIDER: blast radius, least privilege, lateral movement
END

QUESTION 5
BEGIN
  CONSIDER: traceback, logs, support tickets, screenshots
END
```

## 🔗 Resources

- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [Python 3.14 `getpass`](https://docs.python.org/3.14/library/getpass.html)
- [Python 3.14 `unittest.mock`](https://docs.python.org/3.14/library/unittest.mock.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Environment variables help separate config from code, but they are not secret managers.
- Config diagnostics should mention names and state, not raw values.
- Secret provider clients need narrow permissions.
- Testable loaders avoid accidental dependence on a real developer machine.

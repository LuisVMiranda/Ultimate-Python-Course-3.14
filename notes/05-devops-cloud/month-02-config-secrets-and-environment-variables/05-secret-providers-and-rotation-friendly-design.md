# Secret Providers And Rotation-Friendly Design

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why secrets need a different boundary from ordinary settings.
- Use an injected secret provider in a small Python design.
- Redact secret-related status reports.
- Describe secret rotation in beginner-friendly terms.
- Test secret lookup without real credentials.

## 🧠 Layman Explanation

A secret is a value that proves the program is allowed to access something. If a normal setting is like a preference, a secret is like a key.

Key handling needs extra care. You do not print keys in logs, commit keys to the repository, or design the program so changing a key requires editing source code.

> Key mental model: secrets should be requested through a locked drawer, not written on the workbench.

## 🌍 Why This Matters

DevOps and cloud systems rely on credentials: API tokens, database passwords, signing keys, SSH keys, cloud access keys, and webhook secrets. Leaking one value can expose infrastructure or private data.

A rotation-friendly design lets the operations team change a secret without rewriting application logic. The code asks a provider for `PAYMENTS_API_TOKEN`; the provider decides whether that value comes from a local test dictionary, process environment, platform secret store, or cloud secret manager.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Professional Habit |
|---|---|---|
| Secret | Access-granting value | Never print or commit it |
| Secret name | Label used to request the secret | Safe to log carefully |
| Provider | Boundary that fetches secrets | Inject it for tests |
| Rotation | Replacing a secret with a new one | Avoid hard-coded values |
| Redaction | Safe display replacement | Show `<redacted>` or status only |

Secret reports should show status, not value:

| Report Field | Safe? | Example |
|---|---|---|
| secret name | Usually safe with care | `PAYMENTS_API_TOKEN` |
| secret present | Yes | `present` |
| secret length | Sometimes risky | avoid unless needed |
| secret value | No | never in logs |

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Protocol


class SecretProvider(Protocol):
    def get_secret(self, name: str) -> str | None:
        """Return the secret value, or None when it is unavailable."""


@dataclass(frozen=True)
class MappingSecretProvider:
    values: Mapping[str, str]

    def get_secret(self, name: str) -> str | None:
        return self.values.get(name)


@dataclass(frozen=True)
class SecretCheck:
    name: str
    status: str


def check_required_secret(provider: SecretProvider, name: str) -> SecretCheck:
    value = provider.get_secret(name)
    if value is None:
        return SecretCheck(name=name, status="missing")
    if not value.strip():
        return SecretCheck(name=name, status="empty")
    return SecretCheck(name=name, status="present")


def redacted_secret_report(check: SecretCheck) -> str:
    return f"{check.name}: {check.status}"


if __name__ == "__main__":
    provider = MappingSecretProvider({"PAYMENTS_API_TOKEN": "replace-with-real-provider-later"})
    check = check_required_secret(provider, "PAYMENTS_API_TOKEN")
    print(redacted_secret_report(check))
```

The sample uses a mapping provider because it is easy to test. A real deployment could use an environment-backed provider or cloud secret manager later without changing the validation code.

## ⚠️ Common Mistakes

- Hard-coding a token into source code "temporarily."
- Logging the first few characters of a secret for debugging.
- Designing code that can only read one local `.env` file forever.
- Treating a secret name and a secret value as equally sensitive.
- Making tests depend on real credentials from a developer machine.

## 💡 Reminder

Secret-aware code should prove whether a secret is available without revealing the secret itself.

## 🧼 Clean-Code Lens

- Depend on a provider interface, not one storage mechanism.
- Keep secret lookup at startup or at a narrow boundary.
- Keep tests fake and deterministic.
- Log secret names only when that is acceptable for your organization.
- Document how rotation works before a real incident forces it.

## 🧪 Practice Tasks

1. Add an `EnvironmentSecretProvider` that reads from a supplied mapping.
2. Add a `required_secret_names` list and check all names.
3. Change the report to count missing secrets without listing values.
4. Write a fake provider that returns `None` for every name.
5. Explain how the design would support a future cloud secret manager.

## ✅ Knowledge Check

1. Why is a secret different from an ordinary setting?
2. Why should tests use a fake or mapping secret provider?
3. What does secret rotation mean?
4. Why is logging secret prefixes still risky?
5. Why does the provider design make future storage changes easier?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: provider boundary, present/missing status, fake tests, rotation
  WATCH: hard-coded token, secret prefixes, real credentials in tests
  REVIEW: name versus value and redacted reporting
END
```

## 🔗 Resources

- [Official Python 3.14 `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)
- [Official Python 3.14 `typing.Protocol` documentation](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Official Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)

## 🧭 Takeaways

- Secrets deserve their own access boundary.
- Rotation-friendly designs ask for secret names instead of embedding secret values.
- Tests should prove secret behavior without using real credentials.

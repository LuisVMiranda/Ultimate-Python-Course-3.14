# Tokens, Secrets, and Private Response Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why API tokens must be treated like passwords.
- Load a token from configuration without hard-coding it in source code.
- Redact sensitive headers and private response fields from logs and reports.
- Separate internal sync evidence from publishable summaries.

## 🧠 Layman Explanation

An API token is like a badge that lets your script enter a service. If you paste that badge into code, screenshots, logs, or reports, anyone who sees it may be able to act as your script. Good automation keeps badges out of public places and only publishes data that is meant to be shared.

> Key mental model: secrets unlock systems; private response data can harm people even when it is not a secret.

## 🌍 Why This Matters

Many automation tasks touch customer records, employee data, internal ticket IDs, financial information, or operational details. A script that works correctly but leaks data is not professional. Security is part of correctness.

| Data Type | Example | Handling Habit |
|---|---|---|
| Secret | API token | Load from environment or secret store; never print. |
| Private data | Email address | Redact or exclude from public reports. |
| Internal metadata | Account ID | Keep in restricted evidence if needed. |
| Public metric | Count by status | Usually safe after small-group checks. |

## 📚 Concept Walkthrough

This course uses environment variables for beginner-friendly token loading. That is not the only professional option, but it avoids hard-coding secrets in files. The script should also redact known sensitive headers before logging request metadata.

Private response data is a separate issue. Even without a token leak, raw API records may include people, customer details, or internal notes. Publish summaries by default and keep raw evidence restricted.

## 💻 Code Example

```python
import os
from dataclasses import dataclass
from typing import Mapping


SENSITIVE_HEADER_NAMES = {"authorization", "x-api-key"}
PRIVATE_FIELD_HINTS = ("email", "token", "secret", "customer_name")


@dataclass(frozen=True)
class ApiConfig:
    base_url: str
    token: str
    timeout_seconds: float = 5.0


def load_config_from_environment(environ: Mapping[str, str]) -> ApiConfig:
    base_url = environ.get("COURSE_API_BASE_URL", "").strip()
    token = environ.get("COURSE_API_TOKEN", "").strip()

    if not base_url.startswith("https://"):
        raise ValueError("COURSE_API_BASE_URL must be an https URL.")
    if len(token) < 12:
        raise ValueError("COURSE_API_TOKEN is missing or too short.")

    return ApiConfig(base_url=base_url, token=token)


def build_auth_headers(config: ApiConfig) -> dict[str, str]:
    return {
        "Accept": "application/json",
        "Authorization": f"Bearer {config.token}",
        "User-Agent": "PythonCourseSync/1.0",
    }


def redact_headers(headers: Mapping[str, str]) -> dict[str, str]:
    redacted: dict[str, str] = {}
    for name, value in headers.items():
        if name.lower() in SENSITIVE_HEADER_NAMES:
            redacted[name] = "<redacted>"
        else:
            redacted[name] = value
    return redacted


def public_record_view(record: Mapping[str, object]) -> dict[str, object]:
    public: dict[str, object] = {}
    for key, value in record.items():
        lowered = key.lower()
        if any(hint in lowered for hint in PRIVATE_FIELD_HINTS):
            continue
        public[key] = value
    return public


if __name__ == "__main__":
    fake_environ = {
        "COURSE_API_BASE_URL": "https://api.example.test/v1",
        "COURSE_API_TOKEN": "example-token-12345",
    }
    config = load_config_from_environment(fake_environ)
    headers = build_auth_headers(config)
    print(redact_headers(headers))
    print(public_record_view({"id": "T-1", "status": "open", "email": "person@example.test"}))
```

The example uses a fake environment dictionary so it runs consistently. In a real script, you would pass `os.environ` to `load_config_from_environment()`.

## ⚠️ Common Mistakes

- Committing API tokens to a repository.
- Printing the `Authorization` header while debugging.
- Assuming "only IDs" are always safe to publish.
- Mixing raw response dumps with portfolio reports.
- Keeping secrets in command history by passing them as command-line arguments.

## 💡 Reminder

Protect secrets before the request and private data after the response.

## 🧼 Clean-Code Lens

- Keep configuration loading separate from request execution.
- Use redaction helpers before logging request metadata.
- Prefer environment variables or secret stores over hard-coded tokens.
- Make public report fields explicit.
- Document what data is restricted and what data is publishable.

## 🧪 Practice Tasks

1. Add `COURSE_API_TIMEOUT_SECONDS` parsing with a safe minimum and maximum.
2. Extend `PRIVATE_FIELD_HINTS` for phone numbers and addresses.
3. Design a log message that helps debug a request without exposing the token.
4. Explain why raw API payloads should not be used directly in a portfolio README.

## ✅ Knowledge Check

1. Why should API tokens be treated like passwords?
2. What is the danger of passing secrets as command-line arguments?
3. Why is redacting headers different from filtering response fields?
4. What kind of API result is usually safer to publish?
5. Why is an email address private even if it is not a secret token?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: authorization, command history, logs, response privacy, aggregates
  WATCH: secret exposure and private personal data are related but distinct
END

PRACTICE
BEGIN
  CONSIDER: timeout parsing, field hints, redacted metadata, portfolio boundaries
  WATCH: never hard-code or print bearer token
END
```

## 🔗 Resources

- [Official Python 3.14 `os` documentation](https://docs.python.org/3.14/library/os.html)
- [Official Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Tokens belong in protected configuration, not source files.
- Redact request headers before logging.
- Publish safe summaries, not raw API responses.


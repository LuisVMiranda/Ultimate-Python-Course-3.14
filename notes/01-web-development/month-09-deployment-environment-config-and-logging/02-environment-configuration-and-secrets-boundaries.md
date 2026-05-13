# Environment Configuration and Secrets Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain environment configuration in beginner-friendly language.
- Combine TOML defaults with environment variable overrides.
- Validate required settings before startup.
- Keep secrets out of source code and logs.
- Handle Python 3.14 `tomllib` errors clearly.

## 🧠 Layman Explanation

Configuration is the set of knobs that changes how the same app runs in different places. A restaurant can use the same recipe in a small kitchen or a large kitchen, but the oven temperature, serving schedule, and storage rules still need to be set for that location.

> Key mental model: code should describe behavior; configuration should describe the place where behavior runs.

Secrets are a special kind of configuration. A port number can be visible. A signing key, database password, or API token must be protected.

## 🌍 Why This Matters

Web apps often move through local development, testing, staging, and production. Each environment may use a different port, database, log level, allowed host, or secret key.

If these values are hard-coded, deployment becomes fragile and unsafe. If they are loaded without validation, the app may start in a broken state and fail only after users arrive.

## 📚 Concept Walkthrough

| Setting Type | Good Source | Example | Safety Note |
|---|---|---|---|
| Default behavior | Versioned TOML file | `log_level = "INFO"` | Safe if it contains no secrets. |
| Environment-specific value | Environment variable | `APP_PORT=8080` | Validate type and range. |
| Secret | Environment variable or secrets manager | `APP_SECRET_KEY=...` | Never print or commit. |
| Local-only convenience | Local ignored file | `.env` for learning | Do not rely on it in production. |
| Derived value | Code after validation | absolute data path | Keep derivation deterministic. |

Python's standard library includes `tomllib` for reading TOML, but it does not write TOML. That is fine for deployment defaults because apps usually read configuration at startup.

## 💻 Code Example

This example loads safe defaults from TOML text and overrides selected values from an environment dictionary. Passing the environment as a dictionary keeps the function easy to test.

```python
from dataclasses import dataclass
from pathlib import Path
import os
import tomllib


@dataclass(frozen=True)
class AppConfig:
    environment: str
    host: str
    port: int
    data_dir: Path
    log_level: str
    secret_key: str


def parse_port(raw_value: str) -> int:
    try:
        port = int(raw_value)
    except ValueError as exc:
        raise ValueError("APP_PORT must be an integer") from exc

    if not 1 <= port <= 65535:
        raise ValueError("APP_PORT must be between 1 and 65535")
    return port


def require_secret(env: dict[str, str], name: str) -> str:
    value = env.get(name, "").strip()
    if len(value) < 32:
        raise ValueError(f"{name} must be at least 32 characters")
    return value


def load_config(defaults_toml: str, env: dict[str, str] | None = None) -> AppConfig:
    source_env = dict(os.environ if env is None else env)

    try:
        defaults = tomllib.loads(defaults_toml)
    except tomllib.TOMLDecodeError as exc:
        raise ValueError(f"configuration TOML is invalid near line {exc.lineno}") from exc

    app_defaults = defaults.get("app", {})
    if not isinstance(app_defaults, dict):
        raise ValueError("[app] section is required")

    environment = source_env.get("APP_ENV", str(app_defaults.get("environment", "local")))
    host = source_env.get("APP_HOST", str(app_defaults.get("host", "127.0.0.1")))
    port = parse_port(source_env.get("APP_PORT", str(app_defaults.get("port", "8000"))))
    log_level = source_env.get("APP_LOG_LEVEL", str(app_defaults.get("log_level", "INFO"))).upper()
    data_dir = Path(source_env.get("APP_DATA_DIR", str(app_defaults.get("data_dir", "data")))).resolve()
    secret_key = require_secret(source_env, "APP_SECRET_KEY")

    if environment == "production" and log_level == "DEBUG":
        raise ValueError("production must not use DEBUG logging")

    return AppConfig(environment, host, port, data_dir, log_level, secret_key)


DEFAULTS = """
[app]
environment = "local"
host = "127.0.0.1"
port = 8000
data_dir = "data"
log_level = "INFO"
"""


if __name__ == "__main__":
    demo_env = {"APP_SECRET_KEY": "dev-only-secret-key-that-is-long-enough"}
    config = load_config(DEFAULTS, demo_env)
    print(config.environment, config.host, config.port, config.data_dir, config.log_level)
```

Notice what is not printed: the secret key. A successful startup can confirm that a secret exists without exposing the value.

## ⚠️ Common Mistakes

- Committing real secrets into tutorials, repositories, screenshots, or issue trackers.
- Printing all configuration values during startup.
- Accepting invalid ports and discovering the problem only when the server fails.
- Treating a missing secret as a warning instead of a startup error.
- Letting route handlers call `os.environ` directly.

## 💡 Reminder

Configuration can be visible; secrets must be handled as private input.

## 🧼 Clean-Code Lens

- Load configuration once at startup.
- Convert strings to typed values at the boundary.
- Pass a config object into services that need it.
- Keep secret values out of `repr`, logs, errors, and examples.
- Make tests pass explicit environment dictionaries instead of mutating global process state.

## 🧪 Practice Tasks

1. Add `APP_ALLOWED_HOSTS` as a comma-separated environment value.
2. Add validation that `APP_ENV` must be `local`, `test`, `staging`, or `production`.
3. Write a test case for invalid TOML.
4. Write a test case for an invalid port.
5. Describe where a real production secret should come from on a deployment platform.

## ✅ Knowledge Check

1. What is the difference between configuration and a secret?
2. Why should environment values be converted at startup?
3. Why does the example accept an `env` dictionary argument?
4. What should happen when a required secret is missing?
5. Why is `tomllib` useful even though it cannot write TOML?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: split comma values, allowed env names, TOMLDecodeError, ValueError, secrets manager
  WATCH: printing secret, mutating os.environ in tests, accepting bad port
END

KNOWLEDGE CHECK
BEGIN
  USE: visible setting, private credential, boundary conversion, fail startup, read-only defaults
END
```

## 🔗 Resources

- [Official Python `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Defaults can live in files; secrets should not.
- Environment variables arrive as strings and must be validated.
- Python 3.14 `tomllib` gives useful decode error details.
- A config loader is security-sensitive code.

# Config-Safe Service Starter Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine defaults, config-file values, environment overrides, and secret checks.
- Produce a redacted startup readiness report.
- Start a fake service only after configuration validation passes.
- Test config precedence, invalid settings, redaction, and startup behavior.
- Explain the design as a portfolio-ready DevOps project.

## 🧠 Layman Explanation

The capstone is a gatekeeper for service startup. It reads the setup, checks the risky parts, hides private values, and only then allows the service to start.

It does not run a real web server or contact a real cloud service. The goal is to practice the startup contract safely.

> Key mental model: the starter is a pre-flight checklist, not the airplane.

## 🌍 Why This Matters

Many production incidents begin with bad configuration: the wrong port, missing secret, unsafe debug flag, incorrect region, or a service that starts even though its dependencies are not ready.

This capstone gives learners a realistic portfolio artifact: a small service starter that can be tested without credentials and explained to a hiring manager as operational safety work.

The DevOps and Cloud Agent shapes the startup workflow, the Cybersecurity Agent reviews secret and log handling, the Testing and Quality Agent drives fake-service tests, the Performance and Concurrency Agent keeps checks bounded and startup simple, and the Proofreading Agent checks clarity and retention.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Safety Habit |
|---|---|---|
| Defaults | Provide local-friendly baseline values | no production secrets |
| File config | Store reviewable non-secret settings | parse, then validate |
| Environment overrides | Adapt deployment without code edits | selected names only |
| Secret provider | Fetch required access values | report status, not value |
| Starter | Begin service work after validation | fake service for tests |

Startup decision states:

| State | Meaning | Operator Action |
|---|---|---|
| `ready` | Config valid and secret present | service may start |
| `blocked` | One or more startup rules failed | fix listed fields |
| `started` | Fake service accepted safe config | capture report evidence |

## 💻 Code Example

```python
from __future__ import annotations

import json
import tomllib
import unittest
from dataclasses import asdict, dataclass, replace
from typing import Mapping, Protocol


ALLOWED_ENVIRONMENTS = {"local", "ci", "staging", "production"}
ALLOWED_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str = "inventory-api"
    environment: str = "local"
    port: int = 8080
    log_level: str = "INFO"
    debug: bool = False
    secret_name: str | None = None


@dataclass(frozen=True)
class StartupReport:
    status: str
    public_config: dict[str, str]
    secret_status: str
    errors: list[str]


class SecretProvider(Protocol):
    def get_secret(self, name: str) -> str | None:
        """Return a secret value for name, or None when unavailable."""


@dataclass(frozen=True)
class MappingSecretProvider:
    values: Mapping[str, str]

    def get_secret(self, name: str) -> str | None:
        return self.values.get(name)


@dataclass
class FakeService:
    started_with: ServiceConfig | None = None

    def start(self, config: ServiceConfig, secret_value: str | None) -> None:
        if secret_value is None and config.environment != "local":
            raise RuntimeError("service refused to start without required secret")
        self.started_with = config


def parse_bool(raw: str, name: str) -> bool:
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be true or false")


def load_file_config(toml_text: str, base: ServiceConfig = ServiceConfig()) -> ServiceConfig:
    if not toml_text.strip():
        return base
    service = tomllib.loads(toml_text).get("service", {})
    return replace(
        base,
        service_name=str(service.get("name", base.service_name)),
        environment=str(service.get("environment", base.environment)),
        port=int(service.get("port", base.port)),
        log_level=str(service.get("log_level", base.log_level)).upper(),
        debug=bool(service.get("debug", base.debug)),
        secret_name=service.get("secret_name", base.secret_name),
    )


def apply_environment_overrides(config: ServiceConfig, env: Mapping[str, str]) -> ServiceConfig:
    updated = config
    if "APP_SERVICE_NAME" in env:
        updated = replace(updated, service_name=env["APP_SERVICE_NAME"].strip())
    if "APP_ENVIRONMENT" in env:
        updated = replace(updated, environment=env["APP_ENVIRONMENT"].strip().lower())
    if "APP_PORT" in env:
        updated = replace(updated, port=int(env["APP_PORT"]))
    if "APP_LOG_LEVEL" in env:
        updated = replace(updated, log_level=env["APP_LOG_LEVEL"].strip().upper())
    if "APP_DEBUG" in env:
        updated = replace(updated, debug=parse_bool(env["APP_DEBUG"], "APP_DEBUG"))
    if "APP_SECRET_NAME" in env:
        updated = replace(updated, secret_name=env["APP_SECRET_NAME"].strip())
    return updated


def validate_config(config: ServiceConfig) -> list[str]:
    errors: list[str] = []
    if not config.service_name.strip():
        errors.append("service_name is required")
    if config.environment not in ALLOWED_ENVIRONMENTS:
        errors.append("environment must be local, ci, staging, or production")
    if not 1 <= config.port <= 65535:
        errors.append("port must be between 1 and 65535")
    if config.log_level not in ALLOWED_LOG_LEVELS:
        errors.append("log_level must be DEBUG, INFO, WARNING, or ERROR")
    if config.environment == "production" and config.debug:
        errors.append("debug must be false in production")
    if config.environment != "local" and not config.secret_name:
        errors.append("secret_name is required outside local development")
    return errors


def public_config(config: ServiceConfig) -> dict[str, str]:
    return {
        "service_name": config.service_name,
        "environment": config.environment,
        "port": str(config.port),
        "log_level": config.log_level,
        "debug": str(config.debug),
        "secret_name": config.secret_name or "<not required>",
    }


def build_startup_report(config: ServiceConfig, provider: SecretProvider) -> tuple[StartupReport, str | None]:
    errors = validate_config(config)
    secret_value: str | None = None
    secret_status = "not required"
    if config.secret_name:
        secret_value = provider.get_secret(config.secret_name)
        secret_status = "present" if secret_value else "missing"
        if not secret_value and config.environment != "local":
            errors.append("required secret is missing")
    return (
        StartupReport(
            status="blocked" if errors else "ready",
            public_config=public_config(config),
            secret_status=secret_status,
            errors=errors,
        ),
        secret_value,
    )


def start_from_sources(
    toml_text: str,
    env: Mapping[str, str],
    provider: SecretProvider,
    service: FakeService,
) -> StartupReport:
    config = apply_environment_overrides(load_file_config(toml_text), env)
    report, secret_value = build_startup_report(config, provider)
    if report.status == "ready":
        service.start(config, secret_value)
        return replace(report, status="started")
    return report


class ConfigSafeStarterTests(unittest.TestCase):
    def test_environment_overrides_file_config(self) -> None:
        toml_text = "[service]\nport = 9000\nlog_level = 'warning'\n"
        config = apply_environment_overrides(load_file_config(toml_text), {"APP_PORT": "9100"})
        self.assertEqual(config.port, 9100)
        self.assertEqual(config.log_level, "WARNING")

    def test_blocks_invalid_production_debug(self) -> None:
        config = ServiceConfig(environment="production", debug=True, secret_name="API_TOKEN")
        errors = validate_config(config)
        self.assertIn("debug must be false in production", errors)

    def test_redacted_report_never_contains_secret_value(self) -> None:
        provider = MappingSecretProvider({"API_TOKEN": "super-secret-value"})
        report, _secret = build_startup_report(
            ServiceConfig(environment="production", secret_name="API_TOKEN"),
            provider,
        )
        encoded = json.dumps(asdict(report))
        self.assertIn("present", encoded)
        self.assertNotIn("super-secret-value", encoded)

    def test_blocks_missing_required_secret(self) -> None:
        provider = MappingSecretProvider({})
        report, _secret = build_startup_report(
            ServiceConfig(environment="staging", secret_name="API_TOKEN"),
            provider,
        )
        self.assertEqual(report.status, "blocked")
        self.assertIn("required secret is missing", report.errors)

    def test_starts_fake_service_when_ready(self) -> None:
        provider = MappingSecretProvider({"API_TOKEN": "fake-token"})
        service = FakeService()
        report = start_from_sources(
            "[service]\nenvironment = 'staging'\nsecret_name = 'API_TOKEN'\n",
            {"APP_LOG_LEVEL": "error"},
            provider,
            service,
        )
        self.assertEqual(report.status, "started")
        self.assertIsNotNone(service.started_with)
        self.assertEqual(service.started_with.log_level, "ERROR")


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

Run the capstone as a normal script while learning:

```text
python config_safe_starter.py
```

In a real project, the code would read TOML from a path and environment variables from `os.environ`. The capstone keeps those as arguments so tests remain deterministic and no real secret store is required.

## ⚠️ Common Mistakes

- Starting the service before validating the final merged configuration.
- Letting config-file values override emergency environment variables.
- Logging a dataclass that contains secret values.
- Making tests depend on a real `.env` file or cloud account.
- Treating a fake service as production-ready networking code.

## 💡 Reminder

The capstone proves startup safety, not web framework knowledge.

## 🧼 Clean-Code Lens

- Keep source loading, environment overrides, validation, reporting, and service start separate.
- Inject the secret provider and service boundary.
- Return structured reports for tests and operators.
- Keep secret values out of `StartupReport`.
- Test failure paths before treating the happy path as done.

## 🧪 Practice Tasks

1. Add a `timeout_seconds` setting and validate it.
2. Add a test where `APP_ENVIRONMENT=production` overrides the TOML file.
3. Add a report field named `checked_at` using an injected clock instead of `datetime.now()` inside the function.
4. Add a `region` setting and require it outside local development.
5. Write a README paragraph explaining what the starter refuses to do.

## ✅ Knowledge Check

1. Why does the capstone merge defaults, file config, and environment overrides before validation?
2. Why does `StartupReport` include `secret_status` but not the secret value?
3. Why is `FakeService` useful for testing?
4. Which layer wins when TOML and environment variables disagree?
5. Why is production debug mode blocked?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: precedence, validation, redaction, fake provider, fake service
  WATCH: secret value in report, production debug, missing required secret
  REVIEW: ready versus blocked versus started
END
```

## 🔗 Resources

- [Official Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python 3.14 `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)

## 🧭 Takeaways

- A config-safe starter validates the final startup contract before work begins.
- Secret-aware reports show availability without exposing values.
- Fake providers and fake services let learners prove risky behavior without real credentials.

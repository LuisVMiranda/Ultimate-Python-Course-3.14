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
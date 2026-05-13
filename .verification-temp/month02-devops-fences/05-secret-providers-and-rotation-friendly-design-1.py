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

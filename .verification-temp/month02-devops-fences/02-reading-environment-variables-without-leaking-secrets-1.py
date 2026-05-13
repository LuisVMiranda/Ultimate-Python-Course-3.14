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

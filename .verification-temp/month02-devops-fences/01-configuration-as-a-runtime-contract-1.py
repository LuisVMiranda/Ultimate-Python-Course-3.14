from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ServiceConfig:
    service_name: str
    port: int
    log_level: str
    timeout_seconds: float
    debug: bool


DEFAULT_CONFIG = ServiceConfig(
    service_name="inventory-api",
    port=8080,
    log_level="INFO",
    timeout_seconds=5.0,
    debug=False,
)


def with_local_development_defaults(config: ServiceConfig) -> ServiceConfig:
    return replace(config, log_level="DEBUG", timeout_seconds=2.0, debug=True)


def public_summary(config: ServiceConfig) -> dict[str, str]:
    return {
        "service": config.service_name,
        "port": str(config.port),
        "log_level": config.log_level,
        "timeout_seconds": str(config.timeout_seconds),
        "debug": str(config.debug),
    }


if __name__ == "__main__":
    local_config = with_local_development_defaults(DEFAULT_CONFIG)
    for key, value in public_summary(local_config).items():
        print(f"{key}: {value}")

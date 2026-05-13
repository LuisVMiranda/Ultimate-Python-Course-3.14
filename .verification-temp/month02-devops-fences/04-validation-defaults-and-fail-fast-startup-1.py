from __future__ import annotations

from dataclasses import dataclass


ALLOWED_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR"}


@dataclass(frozen=True)
class StartupConfig:
    environment: str
    port: int
    log_level: str
    debug: bool
    secret_name: str | None


def validate_startup(config: StartupConfig) -> list[str]:
    errors: list[str] = []
    if config.environment not in {"local", "ci", "staging", "production"}:
        errors.append("environment must be local, ci, staging, or production")
    if not 1 <= config.port <= 65535:
        errors.append("port must be between 1 and 65535")
    if config.log_level.upper() not in ALLOWED_LOG_LEVELS:
        errors.append("log_level must be DEBUG, INFO, WARNING, or ERROR")
    if config.environment == "production" and config.debug:
        errors.append("debug must be false in production")
    if config.environment != "local" and not config.secret_name:
        errors.append("secret_name is required outside local development")
    return errors


def startup_status(config: StartupConfig) -> str:
    errors = validate_startup(config)
    if errors:
        return "BLOCKED:\n" + "\n".join(f"- {error}" for error in errors)
    return "READY"


if __name__ == "__main__":
    broken = StartupConfig(
        environment="production",
        port=70000,
        log_level="LOUD",
        debug=True,
        secret_name=None,
    )
    print(startup_status(broken))

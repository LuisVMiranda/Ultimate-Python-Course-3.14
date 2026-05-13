from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class DeviceConfig:
    version: int
    sample_interval_seconds: int
    max_cached_readings: int
    report_level: str
    allow_actuator_commands: bool


SAFE_DEFAULT_CONFIG = DeviceConfig(
    version=1,
    sample_interval_seconds=60,
    max_cached_readings=100,
    report_level="summary",
    allow_actuator_commands=False,
)


def require_keys(data: dict[str, Any], keys: set[str]) -> None:
    missing = keys.difference(data)
    if missing:
        raise ValueError(f"missing required config keys: {sorted(missing)}")


def parse_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "yes", "1"}:
            return True
        if normalized in {"false", "no", "0"}:
            return False
    raise ValueError("expected a Boolean value")


def validate_config(data: dict[str, Any]) -> DeviceConfig:
    required = {"version", "sample_interval_seconds", "max_cached_readings", "report_level", "allow_actuator_commands"}
    require_keys(data, required)

    config = DeviceConfig(
        version=int(data["version"]),
        sample_interval_seconds=int(data["sample_interval_seconds"]),
        max_cached_readings=int(data["max_cached_readings"]),
        report_level=str(data["report_level"]).strip().lower(),
        allow_actuator_commands=parse_bool(data["allow_actuator_commands"]),
    )

    if config.version < SAFE_DEFAULT_CONFIG.version:
        raise ValueError("config version cannot move backward")
    if not 5 <= config.sample_interval_seconds <= 3600:
        raise ValueError("sample interval must be between 5 seconds and 1 hour")
    if not 1 <= config.max_cached_readings <= 10_000:
        raise ValueError("cached reading limit must be positive and bounded")
    if config.report_level not in {"summary", "normal", "debug"}:
        raise ValueError("unsupported report level")
    if config.allow_actuator_commands:
        raise ValueError("actuator commands stay disabled in this remote-config lesson")

    return config


def demo() -> None:
    updates = [
        {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False},
        {"version": 2, "sample_interval_seconds": 0, "max_cached_readings": 250, "report_level": "normal", "allow_actuator_commands": False},
        {"version": 2, "sample_interval_seconds": 30, "max_cached_readings": 250, "report_level": "debug", "allow_actuator_commands": True},
    ]
    active = SAFE_DEFAULT_CONFIG
    for raw in updates:
        try:
            candidate = validate_config(raw)
            active = candidate
            print(f"accepted config: {asdict(active)}")
        except (TypeError, ValueError) as exc:
            print(f"rejected update; keeping version {active.version}: {exc}")


if __name__ == "__main__":
    demo()
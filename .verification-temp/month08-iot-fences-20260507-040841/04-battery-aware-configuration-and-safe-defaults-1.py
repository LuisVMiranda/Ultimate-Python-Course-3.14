import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class MonitorConfig:
    sample_interval_seconds: float = 60.0
    work_window_seconds: float = 2.0
    low_battery_volt: float = 3.3
    max_recent_readings: int = 20
    report_path: str = ".verification-temp/iot-month08/config-report.json"


def validate_config(config: MonitorConfig) -> None:
    if config.sample_interval_seconds < 5:
        raise ValueError("sample_interval_seconds must be at least 5 seconds")
    if not 0 < config.work_window_seconds < config.sample_interval_seconds:
        raise ValueError("work_window_seconds must be positive and shorter than the sample interval")
    if not 0.0 < config.low_battery_volt <= 5.5:
        raise ValueError("low_battery_volt must fit the simulated voltage range")
    if not 1 <= config.max_recent_readings <= 100:
        raise ValueError("max_recent_readings must stay bounded")
    report_path = Path(config.report_path)
    if report_path.is_absolute():
        raise ValueError("report_path must be relative for this local demo")
    lower_path = config.report_path.lower()
    for banned in ["password", "secret", "token", "real-device", "home-address"]:
        if banned in lower_path:
            raise ValueError("report_path contains sensitive-looking text")


def load_config(path: Path) -> MonitorConfig:
    if not path.exists():
        config = MonitorConfig()
        validate_config(config)
        return config
    data = json.loads(path.read_text(encoding="utf-8"))
    config = MonitorConfig(**data)
    validate_config(config)
    return config


def summarize_config(config: MonitorConfig) -> dict[str, float | int | str]:
    validate_config(config)
    return {
        "sample_interval_seconds": config.sample_interval_seconds,
        "work_window_seconds": config.work_window_seconds,
        "low_battery_volt": config.low_battery_volt,
        "max_recent_readings": config.max_recent_readings,
        "privacy_note": "Demo configuration only; no real device identifiers, credentials, or exact locations.",
    }


config = load_config(Path(".verification-temp/iot-month08/missing-config.json"))
print(summarize_config(config))

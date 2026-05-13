# Battery-Aware Configuration and Safe Defaults

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why power settings should be explicit configuration.
- Validate sample intervals, battery thresholds, and report paths.
- Use safe defaults that avoid aggressive polling.
- Keep configuration local and free of real device secrets.

## 🧠 Layman Explanation

Configuration is the device's instruction card. If the card says "check every second forever," the device may waste power. If the card says "sleep between planned checks and warn when battery is low," the device has a better chance of lasting.

> Key mental model: safe defaults make the ordinary path cautious before anyone tunes it.

## 🌍 Why This Matters

Field devices often need different settings for a lab demo, a warehouse, a farm, or a classroom. Hard-coded values make behavior hard to audit. Configuration makes behavior visible, but only if it is validated and kept free of credentials and private identifiers.

| Config field | Why it matters | Safe default habit |
|---|---|---|
| `sample_interval_seconds` | Controls wake frequency | Prefer slower sampling until need is proven |
| `work_window_seconds` | Caps active work | Keep it shorter than the interval |
| `low_battery_volt` | Triggers conservative behavior | Warn before unsafe operation |
| `max_recent_readings` | Bounds memory use | Limit history by default |
| `report_path` | Stores local evidence | Use workspace-local demo paths |

## 📚 Concept Walkthrough

Configuration should be treated as untrusted input. Even when it comes from a local JSON file, validate types, ranges, paths, and privacy assumptions before a monitor uses it.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Accepting a one-second interval because it is exciting in a demo.
- Allowing absolute report paths in beginner examples.
- Hiding low-battery thresholds in several unrelated functions.
- Putting credentials, broker URLs, or real device labels in course examples.
- Letting configuration skip validation because it is "local."

## 💡 Reminder

Local configuration still deserves validation because mistakes travel with code.

## 🧼 Clean-Code Lens

- Keep defaults conservative and visible.
- Validate configuration once before it reaches the runtime loop.
- Keep report paths relative in beginner demos.
- Do not mix credentials with lesson configuration.

## 🧪 Practice Tasks

1. Add a `low_power_interval_multiplier` field.
2. Reject configurations where `report_path` does not end in `.json`.
3. Add a summary field called `estimated_samples_per_hour`.
4. Draft a checklist for reviewing real deployment configuration.

## ✅ Knowledge Check

1. Why should sampling settings be configuration instead of hidden constants?
2. Why does the example reject very short intervals?
3. Why are absolute report paths rejected in this demo?
4. What privacy mistake can configuration files introduce?
5. Why should defaults be conservative?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: visibility, battery drain, workspace-local demo, secrets and identifiers, cautious ordinary path
  WATCH: treating local JSON as automatically safe
END

PRACTICE
BEGIN
  CONSIDER: multiplier field, suffix check, 3600 / interval, deployment checklist
  WATCH: adding real credentials or exact locations
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Power-related behavior should be easy to inspect and tune.
- Configuration must be validated before it controls a monitor.
- Beginner IoT examples should avoid real secrets, identifiers, and private paths.

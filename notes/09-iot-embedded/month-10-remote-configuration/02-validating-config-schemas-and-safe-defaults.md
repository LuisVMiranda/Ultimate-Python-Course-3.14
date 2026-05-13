# Validating Config Schemas And Safe Defaults

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a configuration schema in plain language.
- Build a safe default device configuration.
- Validate required fields, types, ranges, and feature flags.
- Reject unsafe simulated configuration before applying it.

## 🧠 Layman Explanation

A configuration schema is a checklist for settings. It says which settings must be present, what type each setting must be, and which values are allowed. Without that checklist, a device may treat nonsense as instructions.

> Key mental model: defaults keep the device safe when outside instructions are missing or wrong.

## 🌍 Why This Matters

Devices need predictable behavior when remote configuration fails. A sensor should not start sampling every millisecond because a setting was missing, misspelled, or accidentally set to zero. A professional system starts from safe defaults and accepts only settings that pass a clear contract.

| Config concern | Professional response |
|---|---|
| Missing value | Use a safe default or reject the package |
| Wrong type | Convert only when the conversion is explicit and safe |
| Unsafe range | Reject and keep the current known-good config |
| Unknown feature flag | Reject or ignore according to policy |
| Debug behavior | Keep disabled unless deliberately allowed |

## 📚 Concept Walkthrough

Schema validation should happen before the device applies anything. The validator should answer:

1. Are all required keys present?
2. Can each value be converted safely?
3. Is every setting inside a safe teaching range?
4. Are feature flags compatible with the device policy?

The code below keeps the example simple and local. It treats incoming dictionaries as untrusted data and returns a strongly shaped `DeviceConfig` only after checks pass.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Using unsafe defaults such as zero-second intervals or unlimited cache sizes.
- Treating a string like `"false"` as truthy because non-empty strings are truthy in Python.
- Allowing remote configuration to enable actuator behavior without a separate safety review.
- Catching every exception and hiding the reason from local diagnostics.
- Updating the active configuration before validation finishes.

## 💡 Reminder

Safe defaults are not a backup plan after validation fails; they are the baseline that protects the device before any remote update is trusted.

## 🧼 Clean-Code Lens

- Keep defaults in one visible constant.
- Convert external values deliberately instead of relying on truthiness.
- Raise clear validation errors without leaking secrets.
- Return immutable configuration objects so later code does not mutate policy by accident.

## 🧪 Practice Tasks

1. Add a `temperature_alert_celsius` setting with a safe teaching range.
2. Add a rule that only allows `debug` reports when `max_cached_readings` is small.
3. Add an `ignored_unknown_keys` report so operators can see unused settings.
4. Explain why actuator commands are rejected in this beginner remote-config lesson.

## ✅ Knowledge Check

1. What does a configuration schema protect against?
2. Why does the lesson define `SAFE_DEFAULT_CONFIG`?
3. Why is `parse_bool` safer than calling `bool(value)` on outside data?
4. What happens when an update tries to enable actuator commands?
5. Why should validation finish before updating `active`?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: required keys, safe baseline, string truthiness, reject actuator flag, apply after checks
  WATCH: treating conversion as validation
END

PRACTICE
BEGIN
  CONSIDER: alert threshold range, debug policy, unknown-key summary, physical safety boundary
  WATCH: adding hardware control from remote settings
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Configuration schemas turn vague dictionaries into checked policy.
- Defaults should be safe, boring, and visible.
- Remote configuration should reject risky behavior before it reaches the device loop.

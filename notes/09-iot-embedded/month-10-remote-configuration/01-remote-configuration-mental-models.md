# Remote Configuration Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain remote configuration in everyday language.
- Describe why remote configuration is useful for IoT and edge devices.
- Separate configuration changes from code changes.
- Write a small classifier for simulated configuration updates.

## 🧠 Layman Explanation

Remote configuration is like changing the settings on a device without opening the case or rewriting the whole program. The program stays the same, but a trusted setting can say "sample every 30 seconds" instead of "sample every 10 seconds."

> Key mental model: remote configuration changes the knobs, not the machine.

## 🌍 Why This Matters

Real devices often live far away from the developer. They might be in a lab, warehouse, clinic, field station, store, farm, or factory cabinet. A professional team needs a way to adjust safe settings without redeploying the entire application for every small change.

| Change type | Example | Risk level |
|---|---|---|
| Configuration | Sampling interval, report level, feature flag | Safer when validated |
| Code update | New parser, new driver, new algorithm | Higher because behavior changes deeply |
| Manual hardware change | Wiring, sensor replacement, relay change | Requires physical review |
| Secret rotation | Broker password or token change | Security-sensitive and never logged |

Remote configuration is useful, but it is also dangerous when treated casually. A bad setting can drain a battery, flood a network, disable checks, or trigger unsafe actuator behavior.

## 📚 Concept Walkthrough

A remote configuration workflow usually has five parts:

1. A source that provides settings.
2. A parser that converts raw data into Python values.
3. A validator that rejects unsafe values.
4. An applier that updates device behavior.
5. A rollback path when the new settings are missing or bad.

This month keeps the source local and simulated. That keeps the lesson focused on design without live servers, credentials, hardware, or package downloads.

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class ConfigDecision(StrEnum):
    ACCEPT = "accept"
    REJECT = "reject"
    IGNORE = "ignore"


@dataclass(frozen=True)
class ConfigPackage:
    version: int
    sample_interval_seconds: int
    report_level: str
    enable_verbose_diagnostics: bool


@dataclass(frozen=True)
class ConfigReview:
    decision: ConfigDecision
    reason: str


def review_config(package: ConfigPackage, current_version: int) -> ConfigReview:
    if package.version <= current_version:
        return ConfigReview(ConfigDecision.IGNORE, "config is not newer than the active version")
    if not 5 <= package.sample_interval_seconds <= 3600:
        return ConfigReview(ConfigDecision.REJECT, "sample interval is outside the safe teaching range")
    if package.report_level not in {"summary", "normal", "debug"}:
        return ConfigReview(ConfigDecision.REJECT, "report level is not supported")
    if package.enable_verbose_diagnostics and package.report_level != "debug":
        return ConfigReview(ConfigDecision.REJECT, "verbose diagnostics require debug report level")
    return ConfigReview(ConfigDecision.ACCEPT, "config is newer and within safe policy")


def package_from_mapping(data: dict[str, Any]) -> ConfigPackage:
    return ConfigPackage(
        version=int(data["version"]),
        sample_interval_seconds=int(data["sample_interval_seconds"]),
        report_level=str(data["report_level"]).strip().lower(),
        enable_verbose_diagnostics=bool(data["enable_verbose_diagnostics"]),
    )


def demo() -> None:
    samples = [
        {"version": 2, "sample_interval_seconds": 30, "report_level": "normal", "enable_verbose_diagnostics": False},
        {"version": 2, "sample_interval_seconds": 1, "report_level": "normal", "enable_verbose_diagnostics": False},
        {"version": 1, "sample_interval_seconds": 60, "report_level": "summary", "enable_verbose_diagnostics": False},
    ]
    for raw in samples:
        package = package_from_mapping(raw)
        review = review_config(package, current_version=1)
        print(f"version {package.version}: {review.decision} ({review.reason})")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Treating configuration as trusted because it came from a familiar system.
- Letting configuration change code paths that should require a deployment review.
- Accepting intervals, thresholds, or feature flags without boundaries.
- Logging exact device IDs, broker URLs, IP addresses, locations, tokens, or credentials during debugging.
- Forgetting that a stale configuration may be harmless but should not replace a newer active policy.

## 💡 Reminder

Remote configuration should make safe settings adjustable; it should not become a hidden way to run arbitrary behavior.

## 🧼 Clean-Code Lens

- Model accepted values with clear data classes.
- Return a decision object instead of printing inside validation logic.
- Keep version checks separate from range checks.
- Keep the simulated source separate from future network or hardware adapters.

## 🧪 Practice Tasks

1. Add a `send_reports` Boolean setting and decide when it should be allowed.
2. Add a safe range for `max_cached_readings`.
3. Change the demo so it counts accepted, rejected, and ignored configurations.
4. Write a short rule explaining which settings should require a real deployment instead of remote configuration.

## ✅ Knowledge Check

1. What is the difference between a configuration change and a code update?
2. Why should a stale configuration usually be ignored?
3. Which function converts raw dictionaries into a `ConfigPackage`?
4. Why is `sample_interval_seconds` bounded?
5. What private details should not appear in config review logs?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: knobs versus behavior, version ordering, package_from_mapping, battery and network safety, secrets and identifiers
  WATCH: treating local examples as proof of production trust
END

PRACTICE
BEGIN
  CONSIDER: Boolean policy, bounded cache, decision counters, deployment-review boundary
  WATCH: using remote config to bypass code review
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Remote configuration changes settings, not the whole program.
- Every untrusted setting needs validation before it affects behavior.
- Version checks, safe ranges, and privacy-safe logging are basic professional habits.

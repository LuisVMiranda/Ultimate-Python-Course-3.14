# Versioning, Polling, And Rollback Plans

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why remote configuration needs versions.
- Poll a fake configuration source without busy waiting.
- Apply only newer valid settings.
- Roll back to a known-good configuration when updates fail.

## 🧠 Layman Explanation

Version numbers are like page numbers in an instruction manual. If the device is already using page 5, it should not switch back to page 3 just because page 3 arrives late.

> Key mental model: a device should move from one known-good configuration to another, never into confusion.

## 🌍 Why This Matters

Remote systems are not perfectly ordered. A device might miss a check, receive the same package twice, see an old package after a new one, or fail while parsing an update. Professional code treats those cases as normal operating conditions.

| Situation | Expected behavior |
|---|---|
| New valid version | Apply it and remember it as known-good |
| Same version | Ignore it |
| Older version | Ignore it unless a deliberate rollback process exists |
| Invalid version | Reject it and keep current config |
| No update available | Keep current config and wait for the next check |

## 📚 Concept Walkthrough

Polling means checking for updates on an interval. It should not be a tight loop that burns CPU or battery. In real systems, the interval might be driven by a scheduler, event loop, timer, or message. In this lesson, a fake clock makes the behavior testable without sleeping.

Rollback means returning to a known-good policy when a new update cannot be used. For a beginner-friendly simulation, the known-good policy is the last validated configuration.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class DeviceConfig:
    version: int
    sample_interval_seconds: int


DEFAULT_CONFIG = DeviceConfig(version=1, sample_interval_seconds=60)


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("time cannot move backward")
        self.now += seconds


class FakeConfigSource:
    def __init__(self, packages: list[DeviceConfig]) -> None:
        self._packages = packages
        self._index = 0

    def fetch_latest(self) -> DeviceConfig | None:
        if self._index >= len(self._packages):
            return None
        package = self._packages[self._index]
        self._index += 1
        return package


@dataclass
class ConfigManager:
    active: DeviceConfig = DEFAULT_CONFIG
    last_known_good: DeviceConfig = DEFAULT_CONFIG
    last_check_at: float = -999.0
    poll_interval_seconds: float = 30.0

    def should_poll(self, now: float) -> bool:
        return now - self.last_check_at >= self.poll_interval_seconds

    def apply_if_newer(self, candidate: DeviceConfig) -> str:
        if candidate.version <= self.active.version:
            return "ignored stale config"
        if not 5 <= candidate.sample_interval_seconds <= 3600:
            self.active = self.last_known_good
            return "rejected unsafe interval and kept known-good config"
        self.active = candidate
        self.last_known_good = candidate
        return "applied new config"

    def poll_once(self, source: FakeConfigSource, clock: FakeClock) -> str:
        if not self.should_poll(clock.now):
            return "not time to poll yet"
        self.last_check_at = clock.now
        package = source.fetch_latest()
        if package is None:
            return "no update available"
        return self.apply_if_newer(package)


def demo() -> None:
    clock = FakeClock()
    source = FakeConfigSource([
        DeviceConfig(version=2, sample_interval_seconds=30),
        DeviceConfig(version=2, sample_interval_seconds=15),
        DeviceConfig(version=3, sample_interval_seconds=1),
        DeviceConfig(version=4, sample_interval_seconds=120),
    ])
    manager = ConfigManager()

    for _ in range(5):
        print(manager.poll_once(source, clock), manager.active)
        clock.advance(30.0)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Polling in a tight loop instead of using an interval.
- Applying older configuration because it arrived later.
- Treating rollback as "use anything that was previous" instead of "use last known-good."
- Sleeping inside tests instead of using fake time.
- Forgetting that real rollback may need an audit trail, operator approval, and fleet policy.

## 💡 Reminder

Polling asks whether a change exists; validation decides whether the change deserves to affect behavior.

## 🧼 Clean-Code Lens

- Keep polling decisions separate from validation decisions.
- Store `last_known_good` explicitly.
- Use fake clocks in tests instead of real sleeps.
- Keep update messages simple enough to inspect in logs without leaking device details.

## 🧪 Practice Tasks

1. Add a `rejected_count` field to `ConfigManager`.
2. Add a rule that refuses versions that jump ahead by more than 5.
3. Change the fake source so it can return `None` between packages.
4. Write a short rollback checklist for a real device fleet.

## ✅ Knowledge Check

1. Why does remote configuration need version numbers?
2. What prevents the example from polling continuously?
3. Why is `last_known_good` different from "whatever arrived before"?
4. Why should tests avoid real sleeping?
5. What should happen when a newer package has an unsafe interval?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: ordering, poll interval, validated prior state, fake clock, reject and keep known-good
  WATCH: applying arrival order instead of version order
END

PRACTICE
BEGIN
  CONSIDER: counter field, version-gap rule, empty polls, operator rollback plan
  WATCH: rollback without validation evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Versioning protects devices from duplicate, stale, and out-of-order updates.
- Polling must respect intervals so constrained devices do not waste CPU, power, or network capacity.
- Rollback should use a known-good validated configuration, not a random previous payload.

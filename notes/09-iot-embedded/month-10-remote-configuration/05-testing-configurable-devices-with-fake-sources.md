# Testing Configurable Devices With Fake Sources

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why configurable devices need deterministic tests.
- Use fake config sources instead of live servers.
- Test valid updates, stale versions, unsafe values, and rollback behavior.
- Keep tests local, fast, and free from hardware or network dependencies.

## 🧠 Layman Explanation

Testing remote configuration with a fake source is like practicing a fire drill with a training alarm. You can prove the team knows what to do without starting a real emergency.

> Key mental model: fake sources let you test rare configuration failures on purpose.

## 🌍 Why This Matters

Real config failures may happen at inconvenient times. A professional device workflow should be tested before a fleet sees it. Fake sources let you reproduce edge cases: missing packages, duplicate versions, unsafe intervals, tampered payloads, and recovery after rejection.

| Test case | Why it matters |
|---|---|
| New valid update | Proves normal update flow works |
| Duplicate version | Prevents stale config from causing churn |
| Unsafe interval | Protects CPU, battery, and network capacity |
| Missing update | Keeps the device stable during outages |
| Rollback behavior | Proves the system keeps a known-good policy |

## 📚 Concept Walkthrough

The testing pattern is:

1. Keep validation logic pure.
2. Give the manager a fake source.
3. Use fake time or explicit calls instead of sleeping.
4. Assert the active config after each scenario.
5. Keep tests independent and deterministic.

The example below uses `unittest` because it is in the standard library and works without installing packages.

## 💻 Code Example

```python
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class DeviceConfig:
    version: int
    sample_interval_seconds: int


DEFAULT_CONFIG = DeviceConfig(version=1, sample_interval_seconds=60)


class FakeConfigSource:
    def __init__(self, packages: list[DeviceConfig | None]) -> None:
        self.packages = packages
        self.index = 0

    def fetch_latest(self) -> DeviceConfig | None:
        if self.index >= len(self.packages):
            return None
        package = self.packages[self.index]
        self.index += 1
        return package


@dataclass
class ConfigManager:
    active: DeviceConfig = DEFAULT_CONFIG
    last_known_good: DeviceConfig = DEFAULT_CONFIG

    def apply(self, candidate: DeviceConfig | None) -> str:
        if candidate is None:
            return "no update"
        if candidate.version <= self.active.version:
            return "ignored stale"
        if not 5 <= candidate.sample_interval_seconds <= 3600:
            self.active = self.last_known_good
            return "rejected unsafe"
        self.active = candidate
        self.last_known_good = candidate
        return "applied"

    def poll(self, source: FakeConfigSource) -> str:
        return self.apply(source.fetch_latest())


class ConfigManagerTests(unittest.TestCase):
    def test_valid_update_is_applied(self) -> None:
        manager = ConfigManager()
        result = manager.poll(FakeConfigSource([DeviceConfig(2, 30)]))
        self.assertEqual(result, "applied")
        self.assertEqual(manager.active.version, 2)

    def test_stale_update_is_ignored(self) -> None:
        manager = ConfigManager(active=DeviceConfig(3, 45), last_known_good=DeviceConfig(3, 45))
        result = manager.poll(FakeConfigSource([DeviceConfig(2, 20)]))
        self.assertEqual(result, "ignored stale")
        self.assertEqual(manager.active.version, 3)

    def test_unsafe_update_keeps_known_good(self) -> None:
        manager = ConfigManager(active=DeviceConfig(2, 30), last_known_good=DeviceConfig(2, 30))
        result = manager.poll(FakeConfigSource([DeviceConfig(3, 1)]))
        self.assertEqual(result, "rejected unsafe")
        self.assertEqual(manager.active.sample_interval_seconds, 30)

    def test_missing_update_keeps_current_config(self) -> None:
        manager = ConfigManager(active=DeviceConfig(2, 30), last_known_good=DeviceConfig(2, 30))
        result = manager.poll(FakeConfigSource([None]))
        self.assertEqual(result, "no update")
        self.assertEqual(manager.active.version, 2)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

- Testing only the happy path.
- Calling real config servers from beginner tests.
- Sleeping in tests instead of controlling time.
- Sharing mutable fake-source state across tests.
- Verifying only return messages without checking the active configuration.

## 💡 Reminder

Good fake sources let you test conditions that would be hard, expensive, or unsafe to trigger with real devices.

## 🧼 Clean-Code Lens

- Keep each test focused on one behavior.
- Give every test a fresh manager and fake source.
- Assert both the decision and the resulting state.
- Keep network credentials, broker URLs, IP addresses, and real device identifiers out of test fixtures.

## 🧪 Practice Tasks

1. Add a test for two valid updates arriving in sequence.
2. Add a test for repeated duplicate versions.
3. Add a test that rejects a sample interval above one hour.
4. Add a fake source that records how many times it was polled.

## ✅ Knowledge Check

1. Why are fake sources useful for remote-configuration tests?
2. Which test proves stale config does not replace a newer active config?
3. Why should every test create fresh objects?
4. Why is checking `manager.active` important?
5. What should beginner tests avoid connecting to?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: controlled failures, stale test method, isolation, state assertion, real servers and hardware
  WATCH: tests that only print output
END

PRACTICE
BEGIN
  CONSIDER: sequence source, duplicate versions, upper bound, poll counter
  WATCH: shared state between tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Remote configuration needs tests for failure modes, not only normal updates.
- Fake sources keep tests deterministic, local, and safe.
- The active configuration after a poll matters more than a pleasant log message.

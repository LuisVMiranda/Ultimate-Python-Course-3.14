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
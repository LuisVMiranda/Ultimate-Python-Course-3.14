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
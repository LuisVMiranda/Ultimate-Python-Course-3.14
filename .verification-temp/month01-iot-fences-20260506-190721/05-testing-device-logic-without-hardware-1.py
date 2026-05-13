import unittest
from collections.abc import Callable


def alert_status(value: float, low: float = 5.0, high: float = 30.0) -> str:
    if value < -40 or value > 85:
        return "invalid"
    if value <= low:
        return "cold-alert"
    if value >= high:
        return "hot-alert"
    return "ok"


def collect_statuses(
    read_value: Callable[[], float],
    samples: int,
    delay_seconds: float,
    sleeper: Callable[[float], None],
) -> list[str]:
    if samples < 1:
        raise ValueError("samples must be at least 1")
    statuses: list[str] = []
    for index in range(samples):
        statuses.append(alert_status(read_value()))
        if index < samples - 1:
            sleeper(delay_seconds)
    return statuses


class FakeReader:
    def __init__(self, values: list[float]) -> None:
        self._values = values
        self._index = 0

    def __call__(self) -> float:
        value = self._values[self._index]
        self._index += 1
        return value


class FakeSleeper:
    def __init__(self) -> None:
        self.delays: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.delays.append(seconds)


class DeviceLogicTests(unittest.TestCase):
    def test_alert_statuses_are_named(self) -> None:
        self.assertEqual(alert_status(2.0), "cold-alert")
        self.assertEqual(alert_status(22.0), "ok")
        self.assertEqual(alert_status(33.0), "hot-alert")
        self.assertEqual(alert_status(100.0), "invalid")

    def test_loop_uses_fake_reader_and_sleeper(self) -> None:
        reader = FakeReader([22.0, 31.0, 4.0])
        sleeper = FakeSleeper()

        statuses = collect_statuses(reader, samples=3, delay_seconds=0.5, sleeper=sleeper)

        self.assertEqual(statuses, ["ok", "hot-alert", "cold-alert"])
        self.assertEqual(sleeper.delays, [0.5, 0.5])


if __name__ == "__main__":
    unittest.main()

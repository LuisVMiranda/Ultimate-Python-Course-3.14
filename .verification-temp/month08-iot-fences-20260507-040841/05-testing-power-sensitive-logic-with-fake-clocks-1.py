from dataclasses import dataclass
import unittest


@dataclass
class FakeClock:
    now_seconds: float = 0.0

    def monotonic(self) -> float:
        return self.now_seconds

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("cannot move fake clock backward")
        self.now_seconds += seconds


@dataclass(frozen=True)
class MonitorState:
    last_sample_at: float
    low_battery: bool


def effective_interval_seconds(base_interval_seconds: float, low_battery: bool) -> float:
    if base_interval_seconds <= 0:
        raise ValueError("base_interval_seconds must be positive")
    if low_battery:
        return base_interval_seconds * 3
    return base_interval_seconds


def should_take_sample(now: float, state: MonitorState, base_interval_seconds: float) -> bool:
    if now < state.last_sample_at:
        raise ValueError("clock moved backward")
    interval = effective_interval_seconds(base_interval_seconds, state.low_battery)
    return now - state.last_sample_at >= interval


class PowerTimingTests(unittest.TestCase):
    def test_waits_before_interval(self) -> None:
        clock = FakeClock()
        state = MonitorState(last_sample_at=0.0, low_battery=False)
        clock.advance(9.0)
        self.assertFalse(should_take_sample(clock.monotonic(), state, 10.0))

    def test_samples_at_interval(self) -> None:
        clock = FakeClock()
        state = MonitorState(last_sample_at=0.0, low_battery=False)
        clock.advance(10.0)
        self.assertTrue(should_take_sample(clock.monotonic(), state, 10.0))

    def test_low_battery_slows_sampling(self) -> None:
        clock = FakeClock()
        state = MonitorState(last_sample_at=0.0, low_battery=True)
        clock.advance(20.0)
        self.assertFalse(should_take_sample(clock.monotonic(), state, 10.0))
        clock.advance(10.0)
        self.assertTrue(should_take_sample(clock.monotonic(), state, 10.0))


if __name__ == "__main__":
    unittest.main()

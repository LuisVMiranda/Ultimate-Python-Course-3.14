from collections import deque
from dataclasses import dataclass
from time import perf_counter


@dataclass(frozen=True)
class MeterSnapshot:
    sample_count: int
    average_ms: float
    worst_ms: float
    estimated_fps: float


class FrameMeter:
    def __init__(self, max_samples: int = 120) -> None:
        if max_samples <= 0:
            raise ValueError("max_samples must be positive")
        self._samples_ms: deque[float] = deque(maxlen=max_samples)

    def record(self, elapsed_seconds: float) -> None:
        if elapsed_seconds < 0:
            raise ValueError("elapsed_seconds cannot be negative")
        self._samples_ms.append(elapsed_seconds * 1000.0)

    def snapshot(self) -> MeterSnapshot:
        if not self._samples_ms:
            return MeterSnapshot(0, 0.0, 0.0, 0.0)
        average_ms = sum(self._samples_ms) / len(self._samples_ms)
        fps = 1000.0 / average_ms if average_ms else 0.0
        return MeterSnapshot(
            sample_count=len(self._samples_ms),
            average_ms=round(average_ms, 2),
            worst_ms=round(max(self._samples_ms), 2),
            estimated_fps=round(fps, 1),
        )


def measured_call(work) -> float:
    start = perf_counter()
    work()
    return perf_counter() - start


def fake_frame_work() -> None:
    total = 0
    for number in range(5000):
        total += number % 7
    if total < 0:
        raise RuntimeError("unreachable guard")


if __name__ == "__main__":
    meter = FrameMeter(max_samples=20)
    for _ in range(10):
        meter.record(measured_call(fake_frame_work))
    print(meter.snapshot())

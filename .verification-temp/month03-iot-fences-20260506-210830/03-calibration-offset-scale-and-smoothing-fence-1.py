from dataclasses import dataclass
from statistics import fmean


@dataclass(frozen=True)
class Calibration:
    offset_celsius: float = 0.0
    scale: float = 1.0


def apply_calibration(celsius: float, calibration: Calibration) -> float:
    if calibration.scale <= 0:
        raise ValueError("calibration scale must be positive")
    return round((celsius * calibration.scale) + calibration.offset_celsius, 2)


class RollingAverage:
    def __init__(self, window_size: int) -> None:
        if window_size < 1:
            raise ValueError("window_size must be at least 1")
        self.window_size = window_size
        self._values: list[float] = []

    def add(self, value: float) -> float:
        self._values.append(value)
        self._values = self._values[-self.window_size :]
        return round(fmean(self._values), 2)


calibration = Calibration(offset_celsius=-1.5, scale=1.02)
smoother = RollingAverage(window_size=3)

for raw_celsius in [23.0, 24.0, 30.0, 24.5]:
    corrected = apply_calibration(raw_celsius, calibration)
    smoothed = smoother.add(corrected)
    print(corrected, smoothed)
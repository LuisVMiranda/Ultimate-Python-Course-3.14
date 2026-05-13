from collections.abc import Callable
from dataclasses import dataclass
from time import monotonic, sleep


@dataclass(frozen=True)
class Reading:
    value: float
    elapsed_seconds: float


def sample_loop(
    read_value: Callable[[], float],
    sample_count: int,
    delay_seconds: float,
    sleeper: Callable[[float], None] = sleep,
) -> list[Reading]:
    if sample_count < 1:
        raise ValueError("sample_count must be at least 1")
    if delay_seconds < 0:
        raise ValueError("delay_seconds cannot be negative")

    started = monotonic()
    readings: list[Reading] = []
    for index in range(sample_count):
        readings.append(Reading(value=read_value(), elapsed_seconds=monotonic() - started))
        if index < sample_count - 1:
            sleeper(delay_seconds)
    return readings


def main() -> None:
    values = iter([21.8, 22.0, 22.2])

    def fake_sensor() -> float:
        return next(values)

    readings = sample_loop(fake_sensor, sample_count=3, delay_seconds=0.1)
    for reading in readings:
        print(f"{reading.elapsed_seconds:.3f}s -> {reading.value:.1f} C")


if __name__ == "__main__":
    main()

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass


@dataclass(frozen=True)
class ResponseBand:
    label: str
    max_hours: int


BANDS = (
    ResponseBand("same-day", 8),
    ResponseBand("next-day", 24),
    ResponseBand("standard", 72),
    ResponseBand("stale", 168),
)


def validate_bands(bands: tuple[ResponseBand, ...]) -> None:
    limits = [band.max_hours for band in bands]
    if limits != sorted(limits):
        raise ValueError("response bands must be sorted by max_hours")
    if len(set(limits)) != len(limits):
        raise ValueError("response band limits must be unique")


def classify_ticket_age(age_hours: int, bands: tuple[ResponseBand, ...] = BANDS) -> str:
    if age_hours < 0:
        raise ValueError("age_hours must not be negative")
    validate_bands(bands)
    limits = [band.max_hours for band in bands]
    index = bisect_right(limits, age_hours)
    if index >= len(bands):
        return "expired"
    return bands[index].label


def main() -> None:
    for age in [1, 8, 9, 25, 100, 200]:
        print(f"{age:>3} hours -> {classify_ticket_age(age)}")


if __name__ == "__main__":
    main()

from dataclasses import dataclass


@dataclass(frozen=True)
class TemperatureThresholds:
    cold_celsius: float = 5.0
    hot_celsius: float = 30.0
    valid_min_celsius: float = -40.0
    valid_max_celsius: float = 85.0


def validate_thresholds(thresholds: TemperatureThresholds) -> None:
    if thresholds.valid_min_celsius >= thresholds.valid_max_celsius:
        raise ValueError("valid minimum must be lower than valid maximum")
    if not thresholds.valid_min_celsius <= thresholds.cold_celsius < thresholds.hot_celsius <= thresholds.valid_max_celsius:
        raise ValueError("alert thresholds must fit inside the valid range")


def classify_temperature(celsius: float, thresholds: TemperatureThresholds) -> str:
    validate_thresholds(thresholds)
    if celsius < thresholds.valid_min_celsius or celsius > thresholds.valid_max_celsius:
        return "invalid"
    if celsius <= thresholds.cold_celsius:
        return "cold-alert"
    if celsius >= thresholds.hot_celsius:
        return "hot-alert"
    return "ok"


thresholds = TemperatureThresholds()
for value in [-80.0, 4.5, 22.0, 31.2, 120.0]:
    print(value, classify_temperature(value, thresholds))
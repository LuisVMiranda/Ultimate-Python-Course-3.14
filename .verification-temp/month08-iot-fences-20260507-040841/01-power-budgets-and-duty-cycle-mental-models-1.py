from dataclasses import dataclass


@dataclass(frozen=True)
class PowerProfile:
    active_current_ma: float
    sleep_current_ma: float
    active_seconds: float
    total_seconds: float


def validate_profile(profile: PowerProfile) -> None:
    if profile.active_current_ma <= 0:
        raise ValueError("active_current_ma must be positive")
    if profile.sleep_current_ma < 0:
        raise ValueError("sleep_current_ma cannot be negative")
    if profile.total_seconds <= 0:
        raise ValueError("total_seconds must be positive")
    if not 0 <= profile.active_seconds <= profile.total_seconds:
        raise ValueError("active_seconds must fit inside total_seconds")


def duty_cycle(profile: PowerProfile) -> float:
    validate_profile(profile)
    return profile.active_seconds / profile.total_seconds


def average_current_ma(profile: PowerProfile) -> float:
    validate_profile(profile)
    sleep_seconds = profile.total_seconds - profile.active_seconds
    active_charge = profile.active_current_ma * profile.active_seconds
    sleep_charge = profile.sleep_current_ma * sleep_seconds
    return (active_charge + sleep_charge) / profile.total_seconds


def estimate_runtime_hours(battery_capacity_mah: float, profile: PowerProfile) -> float:
    if battery_capacity_mah <= 0:
        raise ValueError("battery_capacity_mah must be positive")
    return battery_capacity_mah / average_current_ma(profile)


profile = PowerProfile(active_current_ma=42.0, sleep_current_ma=0.8, active_seconds=2.0, total_seconds=60.0)
print(f"Duty cycle: {duty_cycle(profile):.1%}")
print(f"Average current: {average_current_ma(profile):.2f} mA")
print(f"Estimated runtime: {estimate_runtime_hours(2400.0, profile):.1f} hours")

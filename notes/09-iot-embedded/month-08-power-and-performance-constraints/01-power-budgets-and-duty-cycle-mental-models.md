# Power Budgets and Duty Cycle Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain power budget and duty cycle in everyday language.
- Estimate active time, sleep time, and average current for a simulated device.
- Identify why "just loop faster" is a bad default on battery-powered systems.
- Keep power estimates honest, local, and clearly labeled as approximations.

## 🧠 Layman Explanation

A battery-powered device is like a person trying to finish a long night shift with one water bottle. If it runs around all night, it runs out quickly. If it wakes up only when useful work is needed, it lasts longer.

> Key mental model: duty cycle is the fraction of time a device spends awake and working instead of resting.

## 🌍 Why This Matters

IoT software often lives on small devices with limited power, memory, and cooling. A desktop script can waste a little CPU and still look fine. A field sensor that wakes too often can drain its battery before anyone receives useful data.

| Term | Plain meaning | Professional use |
|---|---|---|
| Power budget | The energy plan for a device | Estimate whether a design can last a shift, day, or month |
| Active current | Current draw while awake | Models expensive work such as sampling, radio use, or processing |
| Sleep current | Current draw while resting | Models the baseline cost of waiting |
| Duty cycle | Active time divided by total time | Compares always-on behavior with low-power scheduling |

## 📚 Concept Walkthrough

Start with a simple estimate before writing hardware code. A simulation cannot prove real battery life because boards, sensors, radios, temperature, battery chemistry, and firmware details matter. It can still catch bad software habits early.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating a rough estimate as a real battery guarantee.
- Ignoring sleep current because it looks small.
- Measuring only the sensor read and forgetting radio, storage, and startup costs.
- Letting a loop run continuously when the device only needs occasional samples.
- Hiding assumptions such as battery capacity, sample interval, and active duration.

## 💡 Reminder

Power-aware design begins with visible assumptions.

## 🧼 Clean-Code Lens

- Keep power values named with units such as `_ma`, `_mah`, and `_seconds`.
- Validate every estimate input before calculating.
- Separate estimation from printing, logging, and reporting.
- Make uncertainty explicit in comments, report text, and portfolio explanations.

## 🧪 Practice Tasks

1. Compare a 2-second active window with a 10-second active window.
2. Add a `radio_current_ma` value and include it only during active time.
3. Reject profiles where sleep current is greater than active current unless a warning explains why.
4. Write a short note explaining why the estimate still needs real measurement.

## ✅ Knowledge Check

1. What does duty cycle measure?
2. Why can sleep current still matter over long periods?
3. Which function validates the estimate inputs?
4. Why should unit names appear in variable names?
5. Why is the runtime estimate not a deployment guarantee?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: active fraction, long sleep duration, validate_profile, units in names, hardware measurement
  WATCH: claiming simulation proves real battery life
END

PRACTICE
BEGIN
  CONSIDER: active_seconds, extra current term, validation rule, uncertainty note
  WATCH: hiding assumptions or using real device identifiers
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Adafruit guide: battery power for electronics](https://learn.adafruit.com/all-about-batteries)

## 🧭 Takeaways

- Duty cycle compares awake work time with total time.
- Low-power software makes assumptions visible before hardware is involved.
- Simulated estimates support design thinking, but real devices still need measurement.

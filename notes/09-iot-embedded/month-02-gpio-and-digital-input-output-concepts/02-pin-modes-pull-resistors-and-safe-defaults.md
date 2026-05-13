# Pin Modes, Pull Resistors, and Safe Defaults

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain pin modes, pull-up resistors, and pull-down resistors in plain language.
- Model active-high and active-low wiring choices.
- Apply safe output defaults at startup.
- Validate a simple pin configuration before running control logic.

## 🧠 Layman Explanation

An unwired input pin can be like a doorbell wire waving in the wind: it may seem on, off, or random. Pull resistors give the pin a default answer when nobody is pressing the button.

> Key mental model: a pull resistor gives an input pin a calm resting state.

## 🌍 Why This Matters

In real products, startup behavior matters. A motor, relay, or bright light should not briefly turn on just because the program has not configured pins yet. Even with a harmless LED, learners should build the habit of choosing safe defaults and documenting the wiring assumption.

| Configuration idea | Everyday meaning | Risk if ignored |
|---|---|---|
| Input mode | Program listens | Accidental writes or unclear intent |
| Output mode | Program controls | Unsafe startup state |
| Pull-up | Resting state is high | Pressed state may be low |
| Pull-down | Resting state is low | Pressed state may be high |
| Active-low | Low means "on" or "pressed" | Backward behavior if guessed |

## 📚 Concept Walkthrough

Active-high means a high signal represents the active condition. Active-low means a low signal represents the active condition. Neither is automatically wrong. The important professional habit is to make the choice explicit in configuration and never hide it inside a random comparison.

For this month, the configuration is simulated. Later, a real board adapter could translate the same ideas into board-specific calls.

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import Enum


class PinMode(Enum):
    INPUT = "input"
    OUTPUT = "output"


class Pull(Enum):
    NONE = "none"
    UP = "up"
    DOWN = "down"


class DigitalState(Enum):
    LOW = 0
    HIGH = 1


@dataclass(frozen=True)
class PinConfig:
    name: str
    mode: PinMode
    pull: Pull = Pull.NONE
    active_low: bool = False
    safe_state: DigitalState = DigitalState.LOW


def validate_config(config: PinConfig) -> list[str]:
    problems: list[str] = []
    if not config.name.strip():
        problems.append("pin name is required")
    if config.mode is PinMode.OUTPUT and config.pull is not Pull.NONE:
        problems.append(f"{config.name}: output pins should not use input pull settings")
    if config.mode is PinMode.INPUT and config.pull is Pull.NONE:
        problems.append(f"{config.name}: input pins need a documented resting state")
    return problems


def is_active(config: PinConfig, state: DigitalState) -> bool:
    if config.active_low:
        return state is DigitalState.LOW
    return state is DigitalState.HIGH


def startup_plan(configs: list[PinConfig]) -> list[str]:
    lines: list[str] = []
    for config in configs:
        problems = validate_config(config)
        if problems:
            lines.extend(problems)
            continue
        if config.mode is PinMode.OUTPUT:
            lines.append(f"set {config.name} to safe {config.safe_state.name.lower()}")
        else:
            lines.append(f"read {config.name} with pull-{config.pull.value}")
    return lines


def main() -> None:
    configs = [
        PinConfig("button-1", PinMode.INPUT, pull=Pull.UP, active_low=True),
        PinConfig("status-led", PinMode.OUTPUT, safe_state=DigitalState.LOW),
    ]
    print("\n".join(startup_plan(configs)))
    print("button pressed?", is_active(configs[0], DigitalState.LOW))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Assuming a pressed button always reads high.
- Forgetting to choose a resting state for inputs.
- Starting output pins in an unsafe state.
- Hiding active-low behavior inside scattered `if state == LOW` checks.
- Treating a simulated config as a real wiring diagram without review.

## 💡 Reminder

Write the wiring assumption once, then make the rest of the program ask the configuration what "active" means.

## 🧼 Clean-Code Lens

- Store pin behavior in a small immutable data class.
- Keep validation separate from the control loop.
- Use one helper such as `is_active()` for active-low logic.
- Prefer safe output states at startup.
- Return readable validation problems instead of failing silently.

## 🧪 Practice Tasks

1. Add a second button that uses `Pull.DOWN` and `active_low=False`.
2. Add a warning when an output pin starts high.
3. Write one sentence explaining active-low behavior to a teammate.
4. Change `startup_plan()` so it counts how many configs are valid.

## ✅ Knowledge Check

1. What problem does a pull resistor solve?
2. What does active-low mean?
3. Why should output pins have safe startup states?
4. Why should pin configuration be validated before the loop starts?
5. Where should active-low logic live in this example?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: stable resting state, no floating input
END

CHECK 2
BEGIN
  CONSIDER: low signal means active, pressed, or on
END

CHECK 3
BEGIN
  CONSIDER: avoid accidental actuator or LED activation
END

CHECK 4
BEGIN
  CONSIDER: fail early, clear wiring assumption
END

CHECK 5
BEGIN
  CONSIDER: configuration, is_active helper
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [MicroPython documentation: machine.Pin](https://docs.micropython.org/en/latest/library/machine.Pin.html)
- [Adafruit Learn: digital inputs and outputs](https://learn.adafruit.com/circuitpython-digital-inputs-and-outputs)

## 🧭 Takeaways

- Inputs need a stable resting state.
- Active-high and active-low behavior must be explicit.
- Safe defaults are part of professional hardware-adjacent code.


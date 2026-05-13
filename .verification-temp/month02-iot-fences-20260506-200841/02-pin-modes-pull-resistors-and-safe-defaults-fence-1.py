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

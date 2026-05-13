from dataclasses import dataclass
from enum import Enum


class PinMode(Enum):
    INPUT = "input"
    OUTPUT = "output"


class DigitalState(Enum):
    LOW = 0
    HIGH = 1


@dataclass
class SimulatedPin:
    name: str
    mode: PinMode
    state: DigitalState = DigitalState.LOW

    def read(self) -> DigitalState:
        return self.state

    def write(self, state: DigitalState) -> None:
        if self.mode is not PinMode.OUTPUT:
            raise RuntimeError(f"{self.name} is not configured as an output")
        self.state = state


def describe_pin(pin: SimulatedPin) -> str:
    return f"{pin.name}: {pin.mode.value}, {pin.read().name.lower()}"


def main() -> None:
    button = SimulatedPin("button-1", PinMode.INPUT, DigitalState.HIGH)
    led = SimulatedPin("status-led", PinMode.OUTPUT)
    led.write(DigitalState.HIGH)
    print(describe_pin(button))
    print(describe_pin(led))


if __name__ == "__main__":
    main()

from dataclasses import dataclass
from enum import Enum


class DigitalState(Enum):
    LOW = 0
    HIGH = 1


class Feedback(Enum):
    IDLE = "idle"
    ACTIVE = "active"
    ERROR = "error"


@dataclass
class SimulatedLed:
    name: str
    active_low: bool = False
    pin_state: DigitalState = DigitalState.LOW

    def set_on(self, enabled: bool) -> None:
        if self.active_low:
            self.pin_state = DigitalState.LOW if enabled else DigitalState.HIGH
        else:
            self.pin_state = DigitalState.HIGH if enabled else DigitalState.LOW

    def is_lit(self) -> bool:
        if self.active_low:
            return self.pin_state is DigitalState.LOW
        return self.pin_state is DigitalState.HIGH


def apply_feedback(led: SimulatedLed, feedback: Feedback, tick: int) -> None:
    if feedback is Feedback.IDLE:
        led.set_on(False)
    elif feedback is Feedback.ACTIVE:
        led.set_on(True)
    elif feedback is Feedback.ERROR:
        led.set_on(tick % 2 == 0)
    else:
        raise ValueError(f"unsupported feedback: {feedback}")


def main() -> None:
    led = SimulatedLed("status-led", active_low=False)
    for tick, feedback in enumerate([Feedback.IDLE, Feedback.ACTIVE, Feedback.ERROR, Feedback.ERROR]):
        apply_feedback(led, feedback, tick)
        print(feedback.value, "pin:", led.pin_state.name.lower(), "lit:", led.is_lit())


if __name__ == "__main__":
    main()

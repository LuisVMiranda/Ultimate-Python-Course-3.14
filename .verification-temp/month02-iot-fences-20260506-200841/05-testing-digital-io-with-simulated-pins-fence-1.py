import unittest
from dataclasses import dataclass
from enum import Enum


class DigitalState(Enum):
    LOW = 0
    HIGH = 1


@dataclass
class FakePin:
    name: str
    state: DigitalState = DigitalState.LOW

    def read(self) -> DigitalState:
        return self.state

    def write(self, state: DigitalState) -> None:
        self.state = state


def active_value(state: DigitalState, active_low: bool) -> bool:
    return state is DigitalState.LOW if active_low else state is DigitalState.HIGH


def drive_led_for_button(button: FakePin, led: FakePin, button_active_low: bool) -> None:
    pressed = active_value(button.read(), button_active_low)
    led.write(DigitalState.HIGH if pressed else DigitalState.LOW)


class DigitalIoTests(unittest.TestCase):
    def test_active_low_button_reads_pressed_when_low(self) -> None:
        button = FakePin("button", DigitalState.LOW)
        self.assertTrue(active_value(button.read(), active_low=True))

    def test_active_high_button_reads_pressed_when_high(self) -> None:
        button = FakePin("button", DigitalState.HIGH)
        self.assertTrue(active_value(button.read(), active_low=False))

    def test_controller_turns_led_on_for_pressed_button(self) -> None:
        button = FakePin("button", DigitalState.LOW)
        led = FakePin("led")
        drive_led_for_button(button, led, button_active_low=True)
        self.assertEqual(led.read(), DigitalState.HIGH)

    def test_controller_turns_led_off_for_released_button(self) -> None:
        button = FakePin("button", DigitalState.HIGH)
        led = FakePin("led", DigitalState.HIGH)
        drive_led_for_button(button, led, button_active_low=True)
        self.assertEqual(led.read(), DigitalState.LOW)


if __name__ == "__main__":
    unittest.main()

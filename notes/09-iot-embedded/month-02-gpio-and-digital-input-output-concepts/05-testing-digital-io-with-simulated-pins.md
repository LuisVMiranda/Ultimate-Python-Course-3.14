# Testing Digital I/O with Simulated Pins

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test digital input and output rules without hardware.
- Use simulated pins to verify controller decisions.
- Write deterministic tests for active-low behavior and debounce timing.
- Identify which claims still require real hardware validation.

## 🧠 Layman Explanation

Testing GPIO logic without hardware is like rehearsing a stage play before opening night. You cannot prove the theater lights are wired correctly, but you can prove the actors know their lines and timing.

> Key mental model: simulated pin tests prove the software contract, not the physical circuit.

## 🌍 Why This Matters

Hardware can be scarce, fragile, expensive, or connected to things that should not move unexpectedly. A professional workflow tests pure decisions first, then does careful hardware checks later. This reduces risk and makes bugs easier to isolate.

| Test target | What it can prove | What it cannot prove |
|---|---|---|
| Active-low helper | Pressed state is interpreted correctly | Actual wiring matches the config |
| LED adapter | Feedback maps to pin state | LED resistor is correct |
| Debouncer | Events happen after stable timing | Physical switch bounce profile |
| Controller | Button event drives LED feedback | Board pin numbering is correct |

## 📚 Concept Walkthrough

The testable design has three boundaries:

1. Fake pins hold states in memory.
2. Logic functions convert states into events or feedback.
3. Tests assert the visible behavior.

The tests should avoid real sleeping, real GPIO imports, and real device identifiers.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Claiming simulated tests prove a real circuit is safe.
- Importing board-specific GPIO packages inside pure tests.
- Sleeping during tests instead of injecting time or states.
- Testing only the happy path where the button is pressed.
- Forgetting active-low and released-state test cases.

## 💡 Reminder

Use simulation to narrow software bugs before hardware enters the room.

## 🧼 Clean-Code Lens

- Keep fake pins tiny and obvious.
- Test active-high and active-low assumptions separately.
- Assert final pin states, not printed text.
- Keep hardware imports outside pure logic modules.
- Name tests after the behavior they protect.

## 🧪 Practice Tasks

1. Add a test for a second LED that stays off.
2. Add a test that starts the LED high and verifies release turns it low.
3. Change the controller so active-low LEDs are supported.
4. Write a comment listing what the tests do not prove about real hardware.

## ✅ Knowledge Check

1. What can simulated pin tests prove?
2. What can simulated pin tests not prove?
3. Why should tests avoid real sleeping?
4. Why test both active-high and active-low behavior?
5. Why should hardware imports stay outside pure tests?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: software rules, state mapping, controller decisions
END

CHECK 2
BEGIN
  CONSIDER: wiring, voltage, board pin numbering
END

CHECK 3
BEGIN
  CONSIDER: fast tests, deterministic timing
END

CHECK 4
BEGIN
  CONSIDER: wiring variants, prevent backwards behavior
END

CHECK 5
BEGIN
  CONSIDER: portability, no hardware dependency in CI
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [MicroPython documentation: machine.Pin](https://docs.micropython.org/en/latest/library/machine.Pin.html)

## 🧭 Takeaways

- Simulated tests protect software decisions before hardware testing.
- Active-low behavior deserves explicit tests.
- Real boards still need a separate physical safety checklist.


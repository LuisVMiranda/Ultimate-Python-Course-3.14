# LED Output State and Feedback Patterns

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model LED output state safely.
- Explain active-high and active-low LED wiring.
- Convert user-facing feedback names into pin states.
- Keep LED behavior separate from button-reading logic.

## 🧠 Layman Explanation

An LED is a tiny status sign. Your program should decide what message the sign should show, then a small adapter should translate that message into the pin state the wiring expects.

> Key mental model: choose the feedback meaning first, then translate it to the electrical state.

## 🌍 Why This Matters

LEDs are often the first device output learners control. The habit matters because the same pattern later applies to buzzers, relays, pumps, and displays. A professional program should not scatter hardware-specific on/off rules across the whole codebase.

| Feedback | User meaning | Possible LED behavior |
|---|---|---|
| Idle | Ready and safe | Off or slow blink |
| Pressed | Button accepted | On |
| Error | Invalid state | Fast blink |
| Disabled | Control unavailable | Off |
| Test mode | Running checks | Predictable pattern |

## 📚 Concept Walkthrough

The code below keeps feedback as a domain idea: `IDLE`, `ACTIVE`, or `ERROR`. The LED adapter knows whether the wiring is active-low. That way, the controller can request feedback without knowing the electrical detail.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating "pin high" and "LED on" as the same idea for every circuit.
- Mixing LED feedback rules into button debounce code.
- Using blinking patterns that cannot be tested predictably.
- Forgetting a safe off state for startup and shutdown.
- Making error feedback look identical to normal feedback.

## 💡 Reminder

Keep user-facing feedback names separate from wiring-specific pin states.

## 🧼 Clean-Code Lens

- Model feedback with an enum.
- Keep active-low translation inside the LED adapter.
- Use a `tick` value for predictable blink examples.
- Keep the control decision free of direct pin math.
- Use clear method names such as `set_on()` and `is_lit()`.

## 🧪 Practice Tasks

1. Add a `DISABLED` feedback state that turns the LED off.
2. Make `ERROR` blink every third tick instead of every second tick.
3. Create an active-low LED and compare the printed pin state.
4. Explain why `is_lit()` is useful in tests.

## ✅ Knowledge Check

1. Why can an active-low LED be lit when the pin is low?
2. Why should feedback names be separate from pin states?
3. What does the `tick` value make easier to test?
4. What startup state is safest for most beginner LED examples?
5. How is this LED pattern related to later actuator control?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: wiring convention, low means enabled
END

CHECK 2
BEGIN
  CONSIDER: domain meaning vs electrical detail
END

CHECK 3
BEGIN
  CONSIDER: deterministic blink pattern
END

CHECK 4
BEGIN
  CONSIDER: off, safe default
END

CHECK 5
BEGIN
  CONSIDER: translate command to hardware safely
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [MicroPython documentation: machine.Pin](https://docs.micropython.org/en/latest/library/machine.Pin.html)
- [Adafruit Learn: CircuitPython digital outputs](https://learn.adafruit.com/circuitpython-digital-inputs-and-outputs/digital-outputs)

## 🧭 Takeaways

- LED feedback is a software message, not just a voltage change.
- Active-low wiring must be handled deliberately.
- Predictable feedback patterns are easier to test and debug.


# Digital Signals and GPIO Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain GPIO pins in everyday language.
- Distinguish digital input from digital output.
- Model high and low states with Python enums.
- Describe why beginner GPIO practice should start with simulation.

## 🧠 Layman Explanation

A GPIO pin is like a tiny on/off doorway on a device. Sometimes your program listens at that doorway, such as reading whether a button is pressed. Sometimes your program speaks through that doorway, such as turning an LED on.

> Key mental model: a digital pin usually answers one simple question: is the signal high or low right now?

## 🌍 Why This Matters

Real GPIO pins connect software to voltage. A wrong assumption can make a button read backward, make an LED start in the wrong state, or, on real hardware, risk bad wiring. Professional teams model the behavior first so the program's logic can be tested before any physical board is involved.

| Idea | Plain meaning | Practical use |
|---|---|---|
| GPIO | General-purpose input/output | A programmable pin on a board |
| Digital signal | One of two states | High/low, on/off, pressed/released |
| Input pin | A pin the program reads | Button, switch, limit sensor |
| Output pin | A pin the program controls | LED, buzzer, relay driver |
| Simulation | A fake pin in Python | Safe testing before hardware |

## 📚 Concept Walkthrough

Digital does not mean "simple enough to ignore." It means the software treats the signal as one of two states. The actual electronics may involve voltage levels, resistors, bounce, noise, and board-specific rules, but the first software model should be clear: a pin has a direction and a state.

In Python, enums make these states explicit. The code can say `DigitalState.HIGH` instead of using mysterious `1` and `0` values everywhere.

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Treating `1` and `0` as obvious instead of naming what they mean.
- Reading from and writing to pins without tracking pin direction.
- Assuming every device uses the same voltage, pin numbering, or pressed state.
- Testing only with real hardware, which makes logic harder to repeat.
- Forgetting that simulated success does not prove wiring is safe.

## 💡 Reminder

Name the pin's direction and state before writing control logic.

## 🧼 Clean-Code Lens

- Use enums for repeated state names.
- Keep pin simulation small and replaceable.
- Raise clear errors when code writes to an input pin.
- Avoid global pin objects in examples.
- Make hardware-facing behavior easy to fake in tests.

## 🧪 Practice Tasks

1. Add a `DigitalState` comparison that prints `"pressed"` when the button is high.
2. Create a second LED pin and write it low.
3. Change `describe_pin()` so it includes the numeric state value.
4. Explain which class would later be replaced by a real hardware adapter.

## ✅ Knowledge Check

1. What does GPIO mean in practical beginner terms?
2. Why is `DigitalState.HIGH` clearer than the number `1`?
3. What should happen if code writes to an input pin?
4. Why does simulation help before real hardware?
5. What is one thing simulation cannot prove?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: general-purpose, input, output, board pin
END

CHECK 2
BEGIN
  CONSIDER: readable intent, fewer magic numbers
END

CHECK 3
BEGIN
  CONSIDER: clear error, wrong direction
END

CHECK 4
BEGIN
  CONSIDER: repeatable tests, safer learning, no board required
END

CHECK 5
BEGIN
  CONSIDER: wiring, voltage, board-specific behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [MicroPython documentation: machine module](https://docs.micropython.org/en/latest/library/machine.html)
- [Adafruit CircuitPython documentation](https://docs.circuitpython.org/)

## 🧭 Takeaways

- GPIO code should name input, output, high, and low clearly.
- Simulated pins let you test software behavior before hardware.
- Real hardware still needs board-specific safety checks later.


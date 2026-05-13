# Button Input, Debounce, and Events

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain button bounce in beginner-friendly language.
- Convert raw button states into stable button events.
- Use injected time values so debounce logic is testable.
- Avoid busy-wait loops while reading inputs.

## 🧠 Layman Explanation

A physical button does not always change from off to on perfectly. For a few tiny moments, it may chatter between states. Debouncing is the software habit of waiting for the signal to settle before trusting the change.

> Key mental model: debounce is a small patience rule for noisy button input.

## 🌍 Why This Matters

Without debounce logic, one press can look like many presses. In games, kiosks, lab tools, and device controls, that can cause duplicate menu actions, repeated commands, or confusing feedback. Good code separates raw readings from accepted events.

| Term | Meaning | Professional habit |
|---|---|---|
| Raw state | What the pin says right now | May be noisy |
| Stable state | State accepted after waiting | Used by decisions |
| Debounce window | Required quiet time | Chosen and documented |
| Event | Meaningful change | Pressed or released |
| Fake clock | Test-controlled time | Avoids slow tests |

## 📚 Concept Walkthrough

The debouncer below receives a raw pressed/not-pressed value and a timestamp. It only accepts a new stable state if the raw state has stayed different long enough. The control loop can call this object repeatedly, but tests can pass exact timestamps without waiting in real time.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ButtonEvent:
    kind: str
    time_seconds: float


class DebouncedButton:
    def __init__(self, debounce_seconds: float = 0.03) -> None:
        if debounce_seconds <= 0:
            raise ValueError("debounce_seconds must be positive")
        self.debounce_seconds = debounce_seconds
        self._stable_pressed = False
        self._candidate_pressed = False
        self._candidate_since = 0.0

    def update(self, raw_pressed: bool, now: float) -> ButtonEvent | None:
        if raw_pressed != self._candidate_pressed:
            self._candidate_pressed = raw_pressed
            self._candidate_since = now
            return None

        waited_long_enough = now - self._candidate_since >= self.debounce_seconds
        if waited_long_enough and self._stable_pressed != self._candidate_pressed:
            self._stable_pressed = self._candidate_pressed
            kind = "pressed" if self._stable_pressed else "released"
            return ButtonEvent(kind, now)
        return None


def collect_events(samples: list[tuple[float, bool]]) -> list[ButtonEvent]:
    button = DebouncedButton(debounce_seconds=0.05)
    events: list[ButtonEvent] = []
    for now, raw_pressed in samples:
        event = button.update(raw_pressed, now)
        if event is not None:
            events.append(event)
    return events


def main() -> None:
    samples = [
        (0.00, False),
        (0.01, True),
        (0.02, False),
        (0.03, True),
        (0.09, True),
        (0.20, False),
        (0.26, False),
    ]
    for event in collect_events(samples):
        print(event.kind, "at", event.time_seconds)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating every raw state change as a real press.
- Adding real `sleep()` calls inside tests.
- Using an infinite loop in beginner examples.
- Forgetting to handle both press and release events.
- Choosing debounce timing without documenting the tradeoff.

## 💡 Reminder

Debounce raw input before it reaches business decisions.

## 🧼 Clean-Code Lens

- Inject timestamps instead of calling time directly in the debouncer.
- Return event objects instead of printing from the logic.
- Keep the debounce window configurable.
- Use clear names for raw, candidate, and stable state.
- Test edge cases around timing boundaries.

## 🧪 Practice Tasks

1. Change the debounce window to `0.10` seconds and predict the output.
2. Add a sample sequence that produces only a release event after a press.
3. Add a counter for accepted press events.
4. Explain why the debouncer should not directly control the LED.

## ✅ Knowledge Check

1. What is button bounce?
2. Why should tests pass fake timestamps?
3. What is the difference between raw state and stable state?
4. Why is a button event better than a print statement inside the debouncer?
5. What tradeoff appears when the debounce window is too long?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: short noisy transitions, repeated raw changes
END

CHECK 2
BEGIN
  CONSIDER: fast deterministic tests, no real waiting
END

CHECK 3
BEGIN
  CONSIDER: immediate reading vs accepted reading
END

CHECK 4
BEGIN
  CONSIDER: separation of logic and output
END

CHECK 5
BEGIN
  CONSIDER: sluggish response, fewer false triggers
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [MicroPython documentation: time](https://docs.micropython.org/en/latest/library/time.html)
- [Adafruit Learn: debouncer library guide](https://learn.adafruit.com/debouncer-library-python-circuitpython-buttons-sensors)

## 🧭 Takeaways

- Button input can be noisy even when the user presses once.
- Debounce logic turns raw readings into trusted events.
- Fake time keeps hardware-adjacent tests fast and repeatable.


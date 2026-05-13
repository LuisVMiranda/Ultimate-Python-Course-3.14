# Button and LED Controller Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine pin configuration, active-low logic, debouncing, LED feedback, and tests.
- Build a simulated button and LED controller that runs without hardware.
- Produce a small local report without private machine details.
- Explain what would need review before connecting the design to real pins.

## 🧠 Layman Explanation

This capstone is a safe rehearsal for a tiny device: a button controls an LED. The code uses simulated pins so you can prove the program's behavior before thinking about wires, voltages, and board libraries.

> Key mental model: prove the controller with fake pins, then treat real hardware as a separate adapter and safety review.

## 🌍 Why This Matters

Button and LED projects look small, but they teach the same boundaries used in serious hardware-adjacent systems: input reading, debounce, output control, safe startup, testing, reports, and clear assumptions. These habits scale to factory stations, kiosks, lab tools, environmental monitors, and edge devices.

| Capstone part | Professional habit |
|---|---|
| Pin config | Wiring assumptions are explicit |
| Safe startup | Outputs begin in a known state |
| Debouncer | Noisy input is filtered |
| Controller | Logic is separate from hardware |
| Tests | Behavior is repeatable without a board |
| Report | Portfolio evidence avoids private paths |

## 📚 Concept Walkthrough

Read the capstone in layers:

1. Enums and data classes describe pins and events.
2. Simulated pins store in-memory state.
3. The debouncer converts raw button samples into accepted events.
4. The controller turns the LED on for accepted presses and off for accepted releases.
5. Tests verify active-low behavior, debounce timing, and safe startup.
6. The demo writes a small report under a local output folder.

## 💻 Code Example

```python
import argparse
import json
import unittest
from dataclasses import asdict, dataclass
from enum import Enum
from pathlib import Path


class DigitalState(Enum):
    LOW = 0
    HIGH = 1


class PinMode(Enum):
    INPUT = "input"
    OUTPUT = "output"


@dataclass(frozen=True)
class PinConfig:
    name: str
    mode: PinMode
    active_low: bool = False
    safe_state: DigitalState = DigitalState.LOW


@dataclass
class SimulatedPin:
    config: PinConfig
    state: DigitalState

    def read(self) -> DigitalState:
        return self.state

    def write(self, state: DigitalState) -> None:
        if self.config.mode is not PinMode.OUTPUT:
            raise RuntimeError(f"{self.config.name} is not an output pin")
        self.state = state

    def force_input(self, state: DigitalState) -> None:
        if self.config.mode is not PinMode.INPUT:
            raise RuntimeError(f"{self.config.name} is not an input pin")
        self.state = state


@dataclass(frozen=True)
class ButtonEvent:
    kind: str
    time_seconds: float


class DebouncedButton:
    def __init__(self, debounce_seconds: float) -> None:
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
        if now - self._candidate_since < self.debounce_seconds:
            return None
        if self._stable_pressed == self._candidate_pressed:
            return None
        self._stable_pressed = self._candidate_pressed
        kind = "pressed" if self._stable_pressed else "released"
        return ButtonEvent(kind, now)


def active_value(state: DigitalState, active_low: bool) -> bool:
    return state is DigitalState.LOW if active_low else state is DigitalState.HIGH


def output_state(enabled: bool, active_low: bool) -> DigitalState:
    if active_low:
        return DigitalState.LOW if enabled else DigitalState.HIGH
    return DigitalState.HIGH if enabled else DigitalState.LOW


class ButtonLedController:
    def __init__(self, button: SimulatedPin, led: SimulatedPin, debounce_seconds: float = 0.05) -> None:
        self.button = button
        self.led = led
        self.debouncer = DebouncedButton(debounce_seconds)
        self.events: list[ButtonEvent] = []
        self.led.write(self.led.config.safe_state)

    def update(self, now: float) -> ButtonEvent | None:
        raw_pressed = active_value(self.button.read(), self.button.config.active_low)
        event = self.debouncer.update(raw_pressed, now)
        if event is None:
            return None
        self.events.append(event)
        self.led.write(output_state(event.kind == "pressed", self.led.config.active_low))
        return event


def build_default_controller() -> ButtonLedController:
    button = SimulatedPin(
        PinConfig("button-1", PinMode.INPUT, active_low=True),
        state=DigitalState.HIGH,
    )
    led = SimulatedPin(
        PinConfig("status-led", PinMode.OUTPUT, active_low=False, safe_state=DigitalState.LOW),
        state=DigitalState.HIGH,
    )
    return ButtonLedController(button, led)


def run_scripted_demo(output_root: Path) -> Path:
    controller = build_default_controller()
    samples = [
        (0.00, DigitalState.HIGH),
        (0.01, DigitalState.LOW),
        (0.03, DigitalState.HIGH),
        (0.04, DigitalState.LOW),
        (0.10, DigitalState.LOW),
        (0.20, DigitalState.HIGH),
        (0.26, DigitalState.HIGH),
    ]
    for now, button_state in samples:
        controller.button.force_input(button_state)
        controller.update(now)

    output_dir = output_root / "iot-month02-button-led-report"
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        "project": "simulated button and LED controller",
        "events": [asdict(event) for event in controller.events],
        "final_led_state": controller.led.read().name,
        "absolute_paths_included": False,
        "hardware_required": False,
    }
    (output_dir / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return output_dir


class ButtonLedControllerTests(unittest.TestCase):
    def test_safe_startup_turns_led_off(self) -> None:
        controller = build_default_controller()
        self.assertEqual(controller.led.read(), DigitalState.LOW)

    def test_active_low_press_turns_led_on_after_debounce(self) -> None:
        controller = build_default_controller()
        controller.button.force_input(DigitalState.LOW)
        self.assertIsNone(controller.update(0.00))
        event = controller.update(0.06)
        self.assertIsNotNone(event)
        self.assertEqual(event.kind, "pressed")
        self.assertEqual(controller.led.read(), DigitalState.HIGH)

    def test_release_turns_led_off_after_debounce(self) -> None:
        controller = build_default_controller()
        controller.button.force_input(DigitalState.LOW)
        controller.update(0.00)
        controller.update(0.06)
        controller.button.force_input(DigitalState.HIGH)
        controller.update(0.07)
        event = controller.update(0.13)
        self.assertEqual(event.kind, "released")
        self.assertEqual(controller.led.read(), DigitalState.LOW)

    def test_demo_report_omits_absolute_paths(self) -> None:
        output = run_scripted_demo(Path("."))
        text = (output / "report.json").read_text(encoding="utf-8")
        self.assertIn('"absolute_paths_included": false', text)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a simulated button and LED controller.")
    parser.add_argument("--output-root", type=Path, default=Path("."), help="local folder for the simulation report")
    parser.add_argument("--test", action="store_true", help="run deterministic tests instead of the demo")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.test:
        unittest.main(argv=["button_led_tests"], exit=False)
        return
    output = run_scripted_demo(args.output_root)
    print(f"wrote simulation report to {output.name}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating the simulated controller as permission to skip hardware review.
- Forgetting to set the LED to a safe state before reading button input.
- Letting button bounce create repeated press events.
- Writing reports that include private absolute paths.
- Mixing future GPIO library calls directly into the controller class.

## 💡 Reminder

The capstone proves the controller contract; real hardware still needs board documentation, wiring review, current limits, and supervised first runs.

## 🧼 Clean-Code Lens

- Keep pin configuration, pin storage, debounce logic, and controller behavior separate.
- Use enums instead of magic numbers.
- Use fake input samples and fake timestamps for deterministic tests.
- Keep local reports minimal and privacy-aware.
- Treat a real GPIO adapter as a future boundary, not a rewrite of the controller.

## 🧪 Practice Tasks

1. Add a second LED that turns on only for release events.
2. Add a `--demo-fast` option that uses a shorter scripted sample list.
3. Add a test for an active-low LED.
4. Write a hardware-readiness checklist with at least five items.
5. Modify the report so it includes event count but not the output path.

## ✅ Knowledge Check

1. Which part of the capstone represents the hardware boundary?
2. Why does the controller write the LED safe state during initialization?
3. Why are timestamps passed into the debouncer?
4. What privacy rule does the report follow?
5. What must be reviewed before this design touches real GPIO pins?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: SimulatedPin today, real adapter later
END

CHECK 2
BEGIN
  CONSIDER: known output state, safe startup
END

CHECK 3
BEGIN
  CONSIDER: deterministic tests, no sleep
END

CHECK 4
BEGIN
  CONSIDER: no absolute paths, no private identifiers
END

CHECK 5
BEGIN
  CONSIDER: board docs, wiring, voltage, current, pin numbering
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [MicroPython documentation: machine.Pin](https://docs.micropython.org/en/latest/library/machine.Pin.html)

## 🧭 Takeaways

- A button and LED project can still teach professional architecture.
- Safe defaults, debounce, tests, and privacy-aware reports matter even in small examples.
- Real GPIO work should be added through a carefully reviewed adapter.


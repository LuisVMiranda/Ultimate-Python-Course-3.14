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

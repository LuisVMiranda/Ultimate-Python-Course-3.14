# Safe Relay Controller Design Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine state modeling, interlocks, cooldowns, watchdog timing, local reporting, and deterministic tests.
- Build a simulated safe relay controller that never touches real hardware by default.
- Explain how privacy-safe reports document decisions without exposing real equipment details.
- Identify what must be reviewed before replacing the simulator with a real hardware adapter.

## 🧠 Layman Explanation

This capstone is a software rehearsal for actuator control. The relay is simulated, but the safety habits are real: start off, require clear conditions, reject stale commands, record reasons, and make tests prove the refusal paths.

> Key mental model: the portfolio-worthy controller is not the one that turns on fastest; it is the one that can explain why turning on was allowed.

## 🌍 Why This Matters

A safe actuator portfolio project should show judgment. Employers and collaborators should see that the learner understands boundaries: software policy first, simulated relay second, real hardware only after qualified review.

| Capstone part | Professional habit |
|---|---|
| `RelayMode` enum | Explicit safe states |
| `SafetyContext` | Interlocks and timing are inspectable |
| `RelayCommand` | Commands have age and purpose |
| `SimulatedRelayAdapter` | Hardware boundary is replaceable |
| `evaluate_command` | Safety policy is pure and testable |
| JSON report | Local, privacy-safe evidence |
| `--test` mode | Reproducible verification |

## 📚 Concept Walkthrough

The capstone has six layers:

1. Data models represent commands, safety context, decisions, and reports.
2. Validation rejects non-demo labels and invalid timing values.
3. The safety policy blocks emergency stop, open interlocks, manual override, cooldown, stale heartbeat, and stale commands.
4. The simulated relay adapter records applied states.
5. The report writer stores local evidence without real equipment names.
6. Unit tests check safe startup, blocked activation, successful simulated activation, watchdog shutdown, cooldown, and privacy.

## 💻 Code Example

```python
import argparse
import json
import unittest
from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path


class RelayMode(Enum):
    SAFE_OFF = "safe_off"
    SIMULATED_ON = "simulated_on"
    BLOCKED = "blocked"
    WATCHDOG_SHUTDOWN = "watchdog_shutdown"


@dataclass(frozen=True)
class RelayCommand:
    command_id: str
    requested_on: bool
    received_at: float
    purpose: str
    max_active_seconds: float = 5.0


@dataclass(frozen=True)
class SafetyContext:
    relay_label: str
    cover_closed: bool
    emergency_stop_pressed: bool
    manual_override_enabled: bool
    now: float
    heartbeat_at: float
    last_activation_at: float
    cooldown_seconds: float = 2.0
    heartbeat_timeout_seconds: float = 4.0


@dataclass(frozen=True)
class RelayDecision:
    mode: RelayMode
    allowed: bool
    reason: str


@dataclass(frozen=True)
class SafetyReport:
    relay_label: str
    final_mode: str
    decisions: list[dict[str, str | bool]]
    privacy_note: str
    hardware_note: str


@dataclass
class SimulatedRelayAdapter:
    applied_modes: list[RelayMode] = field(default_factory=lambda: [RelayMode.SAFE_OFF])

    def apply(self, mode: RelayMode) -> None:
        if mode not in {RelayMode.SAFE_OFF, RelayMode.SIMULATED_ON, RelayMode.WATCHDOG_SHUTDOWN, RelayMode.BLOCKED}:
            raise ValueError("unsupported relay mode")
        if mode in {RelayMode.BLOCKED, RelayMode.WATCHDOG_SHUTDOWN}:
            self.applied_modes.append(RelayMode.SAFE_OFF)
            return
        self.applied_modes.append(mode)

    @property
    def current_mode(self) -> RelayMode:
        return self.applied_modes[-1]


def validate_command(command: RelayCommand) -> None:
    if not command.command_id.startswith("demo-command-"):
        raise ValueError("command_id must use a demo-command- prefix")
    if command.max_active_seconds <= 0:
        raise ValueError("max_active_seconds must be positive")
    if command.requested_on and not command.purpose.strip():
        raise ValueError("activation requests require a purpose")


def validate_context(context: SafetyContext) -> None:
    if not context.relay_label.startswith("demo-relay-"):
        raise ValueError("relay_label must use a demo-relay- prefix")
    if context.cooldown_seconds < 0:
        raise ValueError("cooldown_seconds cannot be negative")
    if context.heartbeat_timeout_seconds <= 0:
        raise ValueError("heartbeat_timeout_seconds must be positive")
    if context.now < context.heartbeat_at or context.now < context.last_activation_at:
        raise ValueError("simulation time cannot move backward")


def evaluate_command(command: RelayCommand, context: SafetyContext) -> RelayDecision:
    validate_command(command)
    validate_context(context)
    if not command.requested_on:
        return RelayDecision(RelayMode.SAFE_OFF, True, "off command accepted")
    if context.emergency_stop_pressed:
        return RelayDecision(RelayMode.BLOCKED, False, "emergency stop is pressed")
    if not context.cover_closed:
        return RelayDecision(RelayMode.BLOCKED, False, "cover interlock is open")
    if context.manual_override_enabled:
        return RelayDecision(RelayMode.BLOCKED, False, "manual override blocks automatic activation")
    if context.now - context.heartbeat_at > context.heartbeat_timeout_seconds:
        return RelayDecision(RelayMode.WATCHDOG_SHUTDOWN, False, "heartbeat expired")
    if context.now - command.received_at > command.max_active_seconds:
        return RelayDecision(RelayMode.WATCHDOG_SHUTDOWN, False, "command expired")
    if context.now - context.last_activation_at < context.cooldown_seconds:
        return RelayDecision(RelayMode.BLOCKED, False, "cooldown active")
    return RelayDecision(RelayMode.SIMULATED_ON, True, "simulated activation allowed")


def run_controller(commands: list[RelayCommand], context: SafetyContext, relay: SimulatedRelayAdapter) -> SafetyReport:
    decisions: list[dict[str, str | bool]] = []
    for command in commands:
        decision = evaluate_command(command, context)
        relay.apply(decision.mode)
        decisions.append(
            {
                "command_id": command.command_id,
                "mode": decision.mode.value,
                "allowed": decision.allowed,
                "reason": decision.reason,
            }
        )
    return SafetyReport(
        relay_label=context.relay_label,
        final_mode=relay.current_mode.value,
        decisions=decisions,
        privacy_note="Local simulation only; report uses demo labels and omits real equipment, rooms, operators, wiring, and access details.",
        hardware_note="Do not connect this pattern to real actuators without qualified electrical, mechanical, safety, and operational review.",
    )


def write_report(report: SafetyReport, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(report), indent=2), encoding="utf-8")
    return path


def demo(report_path: Path) -> Path:
    relay = SimulatedRelayAdapter()
    context = SafetyContext(
        relay_label="demo-relay-lab",
        cover_closed=True,
        emergency_stop_pressed=False,
        manual_override_enabled=False,
        now=20.0,
        heartbeat_at=19.0,
        last_activation_at=10.0,
    )
    commands = [
        RelayCommand("demo-command-001", True, 18.0, "simulated inspection"),
        RelayCommand("demo-command-002", False, 20.0, "stop"),
    ]
    return write_report(run_controller(commands, context, relay), report_path)


class SafeRelayControllerTests(unittest.TestCase):
    def test_relay_starts_safe_off(self) -> None:
        relay = SimulatedRelayAdapter()
        self.assertEqual(relay.current_mode, RelayMode.SAFE_OFF)

    def test_open_cover_blocks_activation(self) -> None:
        decision = evaluate_command(
            RelayCommand("demo-command-001", True, 10.0, "test"),
            SafetyContext("demo-relay-lab", False, False, False, 11.0, 10.5, 0.0),
        )
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.mode, RelayMode.BLOCKED)

    def test_stale_heartbeat_triggers_watchdog(self) -> None:
        decision = evaluate_command(
            RelayCommand("demo-command-001", True, 10.0, "test"),
            SafetyContext("demo-relay-lab", True, False, False, 15.0, 9.0, 0.0),
        )
        self.assertEqual(decision.mode, RelayMode.WATCHDOG_SHUTDOWN)

    def test_cooldown_blocks_activation(self) -> None:
        decision = evaluate_command(
            RelayCommand("demo-command-001", True, 10.0, "test"),
            SafetyContext("demo-relay-lab", True, False, False, 11.0, 10.8, 10.0, cooldown_seconds=2.0),
        )
        self.assertEqual(decision.reason, "cooldown active")

    def test_safe_context_allows_simulated_activation(self) -> None:
        decision = evaluate_command(
            RelayCommand("demo-command-001", True, 18.0, "test"),
            SafetyContext("demo-relay-lab", True, False, False, 20.0, 19.0, 10.0),
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, RelayMode.SIMULATED_ON)

    def test_report_is_privacy_safe(self) -> None:
        path = demo(Path(".verification-temp/iot-month07-capstone-tests/report.json"))
        text = path.read_text(encoding="utf-8").lower()
        self.assertIn("demo-relay", text)
        self.assertNotIn("password", text)
        self.assertNotIn("room 101", text)
        self.assertNotIn("gpio", text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a simulated safe relay controller design.")
    parser.add_argument("--test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--report", default=".verification-temp/iot-month07-capstone/report.json")
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["safe-relay-controller"], exit=False)
        return

    path = demo(Path(args.report))
    print(f"Wrote safe relay controller report to {path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Replacing the simulator with real GPIO before software policy, hardware ratings, emergency stops, and qualified review are complete.
- Treating manual override as a way to skip interlocks.
- Forgetting that blocked and watchdog states should apply safe-off to the relay adapter.
- Making report output look realistic by including private equipment labels or locations.
- Testing only the successful simulated activation path.

## 💡 Reminder

A safe relay controller should make the refusal paths visible, tested, and boring.

## 🧼 Clean-Code Lens

- Keep `evaluate_command()` pure so tests can exercise safety policy directly.
- Keep the relay adapter replaceable and simulated by default.
- Keep reports local and privacy-safe.
- Use command-line flags only for deterministic test and demo behavior, not live hardware control.

## 🧪 Practice Tasks

1. Add a `maintenance_lockout_enabled` field to `SafetyContext`.
2. Add a test for manual override blocking automatic activation.
3. Add a report count for blocked commands by reason.
4. Draft a deployment checklist for replacing `SimulatedRelayAdapter` with a real adapter.

## ✅ Knowledge Check

1. Which function owns the main safety policy?
2. Why does the relay adapter apply safe-off for blocked and watchdog decisions?
3. Why does the report use demo labels?
4. What does `--test` verify?
5. What must happen before real actuator hardware is connected?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: evaluate_command, fail-safe adapter behavior, privacy, unit tests, qualified review
  WATCH: treating capstone simulation as deployment approval
END

PRACTICE
BEGIN
  CONSIDER: context field, manual override branch, reason counts, hardware safety checklist
  WATCH: adding live GPIO, shell commands, or real equipment identifiers
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- The capstone keeps actuator control simulated while teaching real safety structure.
- Safety policy, relay adapters, reports, and tests should stay separate.
- Real actuator deployment requires qualified review beyond Python code correctness.

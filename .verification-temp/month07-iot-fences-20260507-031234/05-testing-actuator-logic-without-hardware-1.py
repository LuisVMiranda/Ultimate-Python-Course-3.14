import unittest
from dataclasses import dataclass, field


@dataclass
class SimulatedRelay:
    applied_states: list[str] = field(default_factory=list)

    def apply(self, state: str) -> None:
        if state not in {"safe_off", "simulated_on"}:
            raise ValueError("unsupported relay state")
        self.applied_states.append(state)

    @property
    def current(self) -> str:
        return self.applied_states[-1] if self.applied_states else "safe_off"


def command_relay(relay: SimulatedRelay, *, request_on: bool, interlock_closed: bool, now: float, command_at: float) -> str:
    if not request_on:
        relay.apply("safe_off")
        return "off requested"
    if not interlock_closed:
        relay.apply("safe_off")
        return "interlock open"
    if now - command_at > 5.0:
        relay.apply("safe_off")
        return "command expired"
    relay.apply("simulated_on")
    return "simulated activation"


class ActuatorPolicyTests(unittest.TestCase):
    def test_startup_is_safe_off(self) -> None:
        relay = SimulatedRelay()
        self.assertEqual(relay.current, "safe_off")

    def test_open_interlock_blocks_activation(self) -> None:
        relay = SimulatedRelay()
        reason = command_relay(relay, request_on=True, interlock_closed=False, now=10.0, command_at=9.0)
        self.assertEqual(reason, "interlock open")
        self.assertEqual(relay.current, "safe_off")

    def test_stale_command_returns_safe_off(self) -> None:
        relay = SimulatedRelay()
        reason = command_relay(relay, request_on=True, interlock_closed=True, now=20.0, command_at=10.0)
        self.assertEqual(reason, "command expired")
        self.assertEqual(relay.current, "safe_off")

    def test_fresh_safe_command_can_activate_simulation(self) -> None:
        relay = SimulatedRelay()
        reason = command_relay(relay, request_on=True, interlock_closed=True, now=12.0, command_at=10.0)
        self.assertEqual(reason, "simulated activation")
        self.assertEqual(relay.current, "simulated_on")


if __name__ == "__main__":
    unittest.main()
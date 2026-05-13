# Testing Actuator Logic Without Hardware

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why actuator safety policy should be tested before hardware adapters exist.
- Build deterministic tests with a simulated relay and fake time values.
- Check fail-safe startup, blocked activation, cooldowns, and watchdog shutdown.
- Keep test reports local, privacy-safe, and hardware-free.

## 🧠 Layman Explanation

Testing actuator logic without hardware is like rehearsing emergency procedures with a paper checklist before walking onto the factory floor. The rehearsal does not prove the real floor is safe, but it catches many software mistakes before any output can move or energize.

> Key mental model: simulation tests prove the controller's rules, not the safety of a physical installation.

## 🌍 Why This Matters

Hardware tests are important later, but they are slower, more expensive, and potentially riskier. A professional developer first writes a policy layer that can be tested on any machine. Then a real hardware adapter can be reviewed separately by people who understand wiring, ratings, power, emergency stops, and physical hazards.

| Test target | What it proves | What it does not prove |
|---|---|---|
| State model | Startup and transitions are explicit | Relay board wiring is correct |
| Interlock policy | Unsafe commands are blocked | Physical sensor is installed correctly |
| Watchdog policy | Stale commands shut down | Real clock and process supervision are enough |
| Privacy report | Output omits sensitive labels | Organization compliance is complete |
| Fake relay | Software calls are inspectable | Electrical load is safe |

## 📚 Concept Walkthrough

Good actuator tests cover refusal paths. Beginners often test only "ON works." Safety-focused tests ask harder questions: Does ON fail when the cover is open? Does stale heartbeat stop activation? Does startup begin OFF? Are rejected reasons visible?

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

- Testing only successful activation and not blocked paths.
- Using a real GPIO library in beginner unit tests.
- Treating simulation tests as permission to connect unknown loads.
- Hiding rejection reasons from test assertions.
- Writing test artifacts that include real location, room, device, or operator names.

## 💡 Reminder

Your tests should make unsafe activation boringly easy to reject.

## 🧼 Clean-Code Lens

- Keep the relay adapter tiny and replaceable.
- Make policy functions return reasons that tests can assert.
- Use fake time values instead of waiting.
- Test defaults before testing happy paths.

## 🧪 Practice Tasks

1. Add a test for an explicit OFF command after simulated activation.
2. Add a `cooldown_until` parameter and test the blocked path.
3. Add a test that unsupported relay states raise `ValueError`.
4. Draft a hardware-review checklist that stays outside the unit tests.

## ✅ Knowledge Check

1. What do simulation tests prove in this lesson?
2. What do simulation tests not prove?
3. Why should blocked paths be tested?
4. Why does the fake relay start in `safe_off`?
5. Why should hardware adapters be separate from policy tests?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: software rules, physical installation limits, refusal behavior, safe default, adapter boundary
  WATCH: replacing hardware review with unit tests
END

PRACTICE
BEGIN
  CONSIDER: off branch, cooldown branch, invalid state, separate review checklist
  WATCH: importing real GPIO libraries in default tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Hardware-free tests are the right first step for actuator policy.
- Refusal paths are as important as successful activation paths.
- Real hardware still needs separate electrical, mechanical, operational, and safety review.

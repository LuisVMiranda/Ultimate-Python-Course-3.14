# Actuator Risk And Fail-Safe Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why actuator software is riskier than passive sensor software.
- Describe fail-safe behavior in everyday language.
- Model a simulated actuator request without touching real hardware.
- Identify common unsafe assumptions before writing controller code.

## 🧠 Layman Explanation

A sensor is like a messenger: it tells you what it noticed. An actuator is like a hand: it changes the world. A bad temperature reading may create a bad report, but a bad relay command could start a motor, unlock a latch, energize a heater, or damage equipment.

> Key mental model: actuator code should prove why turning on is allowed, and turning off should always be the easiest path.

## 🌍 Why This Matters

Real IoT work often starts with harmless simulations, then later connects to GPIO pins, relays, pumps, fans, locks, lights, valves, heaters, or motors. Professional developers must treat that transition as a safety boundary. The same clean-code habits you used for sensor data still matter, but actuator code also needs explicit safe defaults, human review, physical constraints, and failure behavior.

| Passive sensor code | Actuator control code |
|---|---|
| Reads the environment | Changes the environment |
| Main risk is bad data | Main risk includes physical harm or damage |
| Invalid values can be rejected later | Invalid commands must be blocked early |
| Tests prove calculations | Tests prove safety policy and state transitions |
| Privacy focuses on readings | Privacy also covers locations and equipment names |

## 📚 Concept Walkthrough

Fail-safe does not mean "nothing can ever go wrong." It means your design chooses the least dangerous state when software is unsure. In this course, every actuator example stays simulated. That is intentional. The learner should first build a small safety model that can be inspected, tested, and explained before any real hardware adapter exists.

Useful vocabulary:

| Term | Plain meaning | Example |
|---|---|---|
| Actuator | A device output that does something physical | Relay, motor, heater, pump, lock |
| Relay | An electrically controlled switch | Turning a simulated circuit on or off |
| Fail-safe | Defaulting to the safer state when uncertain | OFF when config is invalid |
| Interlock | A condition that must be true before action | Door closed before motor starts |
| Watchdog | A timeout that forces safe behavior | Turn off if command is stale |

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import Enum


class RelayState(Enum):
    SAFE_OFF = "safe_off"
    REQUESTED_ON = "requested_on"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class ActuatorRequest:
    command: str
    operator_label: str
    reason: str


@dataclass(frozen=True)
class SafetyDecision:
    state: RelayState
    allowed: bool
    message: str


def evaluate_request(request: ActuatorRequest, *, safety_interlock_closed: bool) -> SafetyDecision:
    command = request.command.strip().lower()
    if command not in {"on", "off"}:
        return SafetyDecision(RelayState.BLOCKED, False, "unknown command")
    if command == "off":
        return SafetyDecision(RelayState.SAFE_OFF, True, "off is always allowed in this simulation")
    if not safety_interlock_closed:
        return SafetyDecision(RelayState.BLOCKED, False, "interlock is open")
    if not request.reason.strip():
        return SafetyDecision(RelayState.BLOCKED, False, "operator reason is required")
    return SafetyDecision(RelayState.REQUESTED_ON, True, "simulated relay activation request accepted")


requests = [
    ActuatorRequest("on", "demo-operator", "maintenance test"),
    ActuatorRequest("on", "demo-operator", ""),
    ActuatorRequest("off", "demo-operator", "stop"),
]

for item in requests:
    decision = evaluate_request(item, safety_interlock_closed=True)
    print(item.command, decision.state.value, decision.message)
```

## ⚠️ Common Mistakes

- Treating actuator output as just another `True` or `False` variable.
- Letting startup code default to ON because it makes a demo look exciting.
- Hiding safety assumptions in comments instead of executable checks.
- Testing only the happy path where every command is valid.
- Using real equipment names, room locations, access codes, or wiring details in portfolio examples.

## 💡 Reminder

For actuator code, OFF should be boring, explicit, and easy to reach.

## 🧼 Clean-Code Lens

- Use enums or named constants for safety states instead of magic strings.
- Keep command validation separate from relay-state changes.
- Make safety decisions return reasons that tests can inspect.
- Keep physical adapters out of beginner examples until the safety policy is already proven.

## 🧪 Practice Tasks

1. Add a `MAINTENANCE_LOCKOUT` state to the enum.
2. Reject ON requests when `operator_label` does not start with `demo-`.
3. Add a table row comparing "simulated relay" and "real relay board."
4. Write two more invalid requests and predict the decision for each.

## ✅ Knowledge Check

1. Why is actuator code riskier than sensor-only code?
2. What does fail-safe mean in this lesson?
3. Why is `RelayState` clearer than a plain boolean?
4. Which command is always allowed in the example simulation?
5. What information should a portfolio report avoid exposing?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: physical effects, safer default, explicit enum state, off path, privacy
  WATCH: claiming simulation proves real hardware safety
END

PRACTICE
BEGIN
  CONSIDER: enum member, operator label validation, safety comparison, invalid command paths
  WATCH: adding real equipment details or live GPIO calls
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Actuator code deserves stricter defaults because it can change the physical world.
- Fail-safe behavior should be represented in code, not only described in comments.
- Beginner actuator examples should stay simulated until safety policy is testable and reviewed.

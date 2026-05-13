# Timing, Watchdogs, And Command Timeouts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why actuator commands should expire.
- Build a simulated watchdog that returns stale commands to safe-off.
- Use monotonic-style fake time in testable logic.
- Avoid busy waits and unbounded activation windows.

## 🧠 Layman Explanation

A watchdog is like a responsible observer. If the controller does not receive fresh proof that the action should continue, the watchdog stops the action. A timeout is the rule that says old commands are not trusted forever.

> Key mental model: an actuator command should have an expiration date, not a blank check.

## 🌍 Why This Matters

Networks disconnect, processes crash, batteries drain, and operators close laptops. If an actuator can stay on forever after one old command, the design is fragile. Professional actuator software limits how long a command can remain active and makes stale-command shutdown visible.

| Timing concern | Safer response |
|---|---|
| Old command | Expire and return to safe-off |
| Missing heartbeat | Trigger watchdog shutdown |
| Long-running activation | Require a maximum active window |
| Fast retry loop | Add pacing instead of busy waiting |
| Unknown clock source | Keep policy testable with injected time |

## 📚 Concept Walkthrough

Python's `time.monotonic()` is useful for measuring elapsed time because it is not meant to go backward like a wall clock can. In beginner examples, you can pass `now` as a number to keep the logic deterministic. Later, a small adapter can call `time.monotonic()` at the boundary.

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import Enum


class ControllerMode(Enum):
    SAFE_OFF = "safe_off"
    ACTIVE = "active"
    WATCHDOG_SHUTDOWN = "watchdog_shutdown"


@dataclass(frozen=True)
class TimedCommand:
    command_id: str
    requested_on: bool
    received_at: float
    max_active_seconds: float


@dataclass(frozen=True)
class TimedDecision:
    mode: ControllerMode
    reason: str


def evaluate_timed_command(command: TimedCommand, *, now: float, heartbeat_at: float, heartbeat_timeout: float) -> TimedDecision:
    if command.max_active_seconds <= 0:
        return TimedDecision(ControllerMode.SAFE_OFF, "invalid active window")
    if heartbeat_timeout <= 0:
        return TimedDecision(ControllerMode.SAFE_OFF, "invalid heartbeat timeout")
    if now < command.received_at or now < heartbeat_at:
        return TimedDecision(ControllerMode.SAFE_OFF, "clock moved backward in simulation")
    if now - heartbeat_at > heartbeat_timeout:
        return TimedDecision(ControllerMode.WATCHDOG_SHUTDOWN, "heartbeat expired")
    if not command.requested_on:
        return TimedDecision(ControllerMode.SAFE_OFF, "off command requested")
    if now - command.received_at > command.max_active_seconds:
        return TimedDecision(ControllerMode.WATCHDOG_SHUTDOWN, "command active window expired")
    return TimedDecision(ControllerMode.ACTIVE, "command is fresh and bounded")


commands = [
    TimedCommand("demo-command-001", True, 100.0, 10.0),
    TimedCommand("demo-command-002", True, 80.0, 10.0),
    TimedCommand("demo-command-003", False, 100.0, 10.0),
]

for command in commands:
    decision = evaluate_timed_command(command, now=105.0, heartbeat_at=103.0, heartbeat_timeout=5.0)
    print(command.command_id, decision.mode.value, decision.reason)
```

## ⚠️ Common Mistakes

- Letting an ON command last forever.
- Measuring elapsed control time only with wall-clock strings.
- Retrying in a tight `while True` loop with no pacing or stop condition.
- Ignoring heartbeat loss because the last command looked valid.
- Making tests wait real seconds when fake time would be clearer.

## 💡 Reminder

Fresh commands can be considered. Stale commands should lose authority.

## 🧼 Clean-Code Lens

- Inject `now` into policy functions so tests can cover time boundaries.
- Use clear names such as `heartbeat_timeout` and `max_active_seconds`.
- Treat backward time movement as a safe-off condition in simulations.
- Keep watchdog behavior separate from report writing and command parsing.

## 🧪 Practice Tasks

1. Add a `minimum_rest_seconds` rule after shutdown.
2. Add an example where the heartbeat expires even though the command is fresh.
3. Add an example where `requested_on` is false.
4. Write a one-paragraph explanation of why `time.monotonic()` belongs at the boundary.

## ✅ Knowledge Check

1. Why should actuator commands expire?
2. What does the watchdog do when a heartbeat is stale?
3. Why does the example pass `now` into the function?
4. What happens when the command's active window expires?
5. Why are tight retry loops dangerous on constrained devices?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: bounded authority, watchdog shutdown, fake time, safe-off, CPU and power
  WATCH: trusting old commands indefinitely
END

PRACTICE
BEGIN
  CONSIDER: rest interval, heartbeat branch, off branch, monotonic boundary adapter
  WATCH: using sleep delays as proof of correctness
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: time.monotonic](https://docs.python.org/3.14/library/time.html#time.monotonic)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Actuator commands should be fresh, bounded, and revocable.
- Watchdogs return simulated control to safe-off when proof of safe operation expires.
- Timing policy is easier to test when time is injected instead of waited on.

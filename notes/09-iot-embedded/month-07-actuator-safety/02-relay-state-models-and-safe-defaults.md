# Relay State Models And Safe Defaults

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why relay state should be modeled explicitly.
- Build a simulated relay that starts in a safe-off state.
- Separate requested state from applied state.
- Write code that rejects unsafe startup and configuration assumptions.

## 🧠 Layman Explanation

A relay is a switch controlled by software. In a safe design, the software does not simply say "turn on." It first knows what state the relay is in, what state was requested, whether the request is allowed, and what to do if anything is missing or confusing.

> Key mental model: a relay controller should know the difference between "wanted," "allowed," and "actually applied."

## 🌍 Why This Matters

In professional systems, a relay may control a fan, lamp, pump, lock, siren, heater, or other output. Even when the device is low voltage, a wrong state can still damage equipment or create unsafe behavior. Modeling state explicitly gives code reviewers and test writers something concrete to inspect.

| Design choice | Safer habit |
|---|---|
| Startup default | Begin at `SAFE_OFF` |
| Requested state | Store separately from applied state |
| Invalid config | Block activation and report why |
| Unknown relay | Treat as unavailable, not on |
| Portfolio output | Use demo labels, not real equipment names |

## 📚 Concept Walkthrough

A relay state model should answer three questions:

1. What does the operator or automation want?
2. Does the safety policy allow it?
3. What state did the simulated output actually apply?

This is why the code below keeps a `RelaySnapshot`. The snapshot is not the relay itself. It is an inspectable record of the decision.

## 💻 Code Example

```python
from dataclasses import dataclass
from enum import Enum


class AppliedState(Enum):
    SAFE_OFF = "safe_off"
    SIMULATED_ON = "simulated_on"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class RelayConfig:
    relay_label: str
    allow_activation: bool
    startup_state: AppliedState = AppliedState.SAFE_OFF


@dataclass(frozen=True)
class RelaySnapshot:
    relay_label: str
    requested: str
    applied: AppliedState
    reason: str


def validate_config(config: RelayConfig) -> None:
    if not config.relay_label.startswith("demo-"):
        raise ValueError("relay label must be privacy-safe and start with demo-")
    if config.startup_state is not AppliedState.SAFE_OFF:
        raise ValueError("startup state must be SAFE_OFF")


def apply_request(config: RelayConfig, requested: str) -> RelaySnapshot:
    validate_config(config)
    normalized = requested.strip().lower()
    if normalized == "off":
        return RelaySnapshot(config.relay_label, normalized, AppliedState.SAFE_OFF, "safe-off requested")
    if normalized != "on":
        return RelaySnapshot(config.relay_label, normalized, AppliedState.BLOCKED, "unknown request")
    if not config.allow_activation:
        return RelaySnapshot(config.relay_label, normalized, AppliedState.BLOCKED, "activation disabled by config")
    return RelaySnapshot(config.relay_label, normalized, AppliedState.SIMULATED_ON, "simulated activation applied")


safe_config = RelayConfig("demo-relay-a", allow_activation=False)
for command in ["on", "off", "pulse"]:
    snapshot = apply_request(safe_config, command)
    print(snapshot.requested, snapshot.applied.value, snapshot.reason)
```

## ⚠️ Common Mistakes

- Combining the operator request and applied relay state into one variable.
- Allowing activation by default because a demo config was empty.
- Accepting real relay labels such as room names, lock names, or machine identifiers.
- Treating an unknown request as OFF without reporting the rejected command.
- Forgetting that a real relay board may have active-low behavior that reverses electrical assumptions.

## 💡 Reminder

Make ON opt-in. Make OFF the default.

## 🧼 Clean-Code Lens

- Keep config validation in one function.
- Use frozen dataclasses for decision records that should not be mutated later.
- Return a `reason` string so tests and logs can explain what happened.
- Keep electrical assumptions out of beginner software until hardware review.

## 🧪 Practice Tasks

1. Add a `max_on_seconds` field to `RelayConfig`.
2. Reject activation when `max_on_seconds` is less than or equal to zero.
3. Add a `maintenance_mode` flag that blocks activation when true.
4. Write three snapshots that a safety reviewer would want to see in a report.

## ✅ Knowledge Check

1. Why should startup state be `SAFE_OFF`?
2. What is the difference between requested and applied state?
3. Why does the example require `demo-` relay labels?
4. What happens when activation is disabled by config?
5. Why might active-low hardware matter later?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: default safety, command versus output, privacy labels, blocked state, electrical inversion
  WATCH: confusing simulation policy with real wiring proof
END

PRACTICE
BEGIN
  CONSIDER: config field, validation branch, maintenance lockout, report evidence
  WATCH: storing real device names in examples
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Relay controllers should model requested, allowed, and applied state separately.
- Safe-off startup should be enforced by code.
- Privacy-safe labels make portfolio examples shareable without exposing real equipment.

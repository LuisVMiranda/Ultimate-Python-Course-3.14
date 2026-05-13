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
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
from dataclasses import dataclass


@dataclass(frozen=True)
class SafetyInputs:
    cover_closed: bool
    emergency_stop_pressed: bool
    manual_override_enabled: bool
    last_command_at: float
    now: float


@dataclass(frozen=True)
class PolicyResult:
    allowed: bool
    reason: str


def debounce_allows_change(last_change_at: float, now: float, *, debounce_seconds: float) -> bool:
    if debounce_seconds < 0:
        raise ValueError("debounce_seconds cannot be negative")
    return now - last_change_at >= debounce_seconds


def evaluate_interlocks(inputs: SafetyInputs, *, cooldown_seconds: float) -> PolicyResult:
    if cooldown_seconds < 0:
        raise ValueError("cooldown_seconds cannot be negative")
    if inputs.emergency_stop_pressed:
        return PolicyResult(False, "emergency stop is pressed")
    if not inputs.cover_closed:
        return PolicyResult(False, "cover interlock is open")
    if inputs.manual_override_enabled:
        return PolicyResult(False, "manual override blocks automatic activation")
    if inputs.now - inputs.last_command_at < cooldown_seconds:
        return PolicyResult(False, "cooldown active")
    return PolicyResult(True, "all simulated interlocks passed")


demo_inputs = [
    SafetyInputs(True, False, False, 10.0, 20.0),
    SafetyInputs(False, False, False, 10.0, 20.0),
    SafetyInputs(True, True, False, 10.0, 20.0),
    SafetyInputs(True, False, True, 10.0, 20.0),
]

for item in demo_inputs:
    result = evaluate_interlocks(item, cooldown_seconds=5.0)
    print(result.allowed, result.reason)

print("debounced:", debounce_allows_change(12.0, 12.3, debounce_seconds=0.25))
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
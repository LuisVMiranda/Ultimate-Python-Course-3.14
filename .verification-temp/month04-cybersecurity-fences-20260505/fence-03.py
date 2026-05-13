from __future__ import annotations

import socket
from dataclasses import dataclass


COMMON_APPROVED_PORTS = {22, 53, 80, 443, 5432}
REVIEW_STATES = {"LISTEN", "ESTABLISHED"}


@dataclass(frozen=True)
class PortReview:
    port: int
    protocol: str
    state: str
    service_hint: str
    review_label: str


def service_hint(port: int, protocol: str) -> str:
    try:
        return socket.getservbyport(port, protocol)
    except OSError:
        return "unknown"


def classify_port_state(port: int, protocol: str, state: str) -> PortReview:
    normalized_protocol = protocol.lower()
    normalized_state = state.upper()

    if normalized_protocol not in {"tcp", "udp"}:
        label = "unsupported_protocol"
    elif not 1 <= port <= 65535:
        label = "invalid_port"
    elif normalized_state not in REVIEW_STATES:
        label = "state_context_needed"
    elif port not in COMMON_APPROVED_PORTS:
        label = "unusual_port_review"
    else:
        label = "common_port_review"

    return PortReview(
        port=port,
        protocol=normalized_protocol,
        state=normalized_state,
        service_hint=service_hint(port, normalized_protocol) if 1 <= port <= 65535 else "invalid",
        review_label=label,
    )


samples = [
    (443, "tcp", "LISTEN"),
    (8443, "tcp", "LISTEN"),
    (53, "udp", "ESTABLISHED"),
    (70000, "tcp", "LISTEN"),
]

for sample in samples:
    print(classify_port_state(*sample))

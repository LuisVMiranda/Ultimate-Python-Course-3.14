from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NetworkObservation:
    source: str
    destination: str
    protocol: str
    evidence_type: str


def classify_observation(observation: NetworkObservation) -> str:
    if observation.evidence_type != "approved_inventory":
        return "out_of_scope"
    if observation.protocol not in {"tcp", "udp"}:
        return "needs_protocol_review"
    if observation.destination.endswith(":0"):
        return "invalid_port_review"
    return "reviewable_inventory_item"


records = [
    NetworkObservation("web-01", "203.0.113.10:443", "tcp", "approved_inventory"),
    NetworkObservation("laptop-07", "198.51.100.20:0", "tcp", "approved_inventory"),
    NetworkObservation("unknown", "example.com:443", "icmp", "approved_inventory"),
    NetworkObservation("web-01", "203.0.113.20:22", "tcp", "unauthorized_scan"),
]

for record in records:
    print(record.destination, classify_observation(record))

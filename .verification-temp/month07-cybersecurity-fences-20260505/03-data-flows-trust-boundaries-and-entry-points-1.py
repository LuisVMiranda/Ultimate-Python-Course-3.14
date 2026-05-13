from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DataFlow:
    flow_id: str
    source: str
    destination: str
    data: str
    crosses_trust_boundary: bool
    controls: tuple[str, ...]


REQUIRED_BOUNDARY_CONTROLS = {"validation", "authentication", "authorization"}


def review_data_flows(flows: list[DataFlow]) -> list[str]:
    findings: list[str] = []
    seen_ids: set[str] = set()
    for flow in flows:
        if flow.flow_id in seen_ids:
            findings.append(f"{flow.flow_id}: duplicate flow ID")
        seen_ids.add(flow.flow_id)

        controls = {control.strip().lower() for control in flow.controls}
        if flow.crosses_trust_boundary:
            missing = sorted(REQUIRED_BOUNDARY_CONTROLS - controls)
            if missing:
                findings.append(f"{flow.flow_id}: missing boundary controls: {', '.join(missing)}")
        if "secret" in flow.data.lower() and "redaction" not in controls:
            findings.append(f"{flow.flow_id}: secret-like data flow needs redaction control")
    return findings


if __name__ == "__main__":
    flows = [
        DataFlow(
            "DF1",
            "browser login form",
            "Python login handler",
            "email and password",
            True,
            ("validation", "authentication", "rate limit", "redaction"),
        ),
        DataFlow(
            "DF2",
            "Python login handler",
            "session cookie",
            "signed session token",
            True,
            ("validation", "authentication", "authorization", "redaction"),
        ),
    ]
    print(review_data_flows(flows) or ["data flows ready for review"])

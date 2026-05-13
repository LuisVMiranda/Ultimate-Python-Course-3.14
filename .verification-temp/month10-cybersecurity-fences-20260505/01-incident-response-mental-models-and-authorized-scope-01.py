from __future__ import annotations

from dataclasses import dataclass


APPROVED_REASONS = {"malware-alert", "account-abuse", "data-exposure", "availability-impact"}


@dataclass(frozen=True)
class TriageRequest:
    incident_id: str
    requester: str
    approver: str
    reason: str
    collection_root: str
    allowed_labels: tuple[str, ...]


def validate_request(request: TriageRequest) -> list[str]:
    issues: list[str] = []
    if not request.incident_id.startswith("IR-"):
        issues.append("incident id should start with IR-")
    if not request.requester.strip():
        issues.append("requester is required")
    if not request.approver.strip():
        issues.append("approver is required before collection")
    if request.reason not in APPROVED_REASONS:
        issues.append("reason must match an approved incident category")
    if not request.collection_root.strip():
        issues.append("collection root is required")
    if not request.allowed_labels:
        issues.append("at least one evidence label is required")
    return issues or ["request is ready for scoped collection"]


def main() -> None:
    request = TriageRequest(
        incident_id="IR-2026-0142",
        requester="helpdesk",
        approver="security-manager",
        reason="account-abuse",
        collection_root="training-fixtures/incidents/ir-2026-0142",
        allowed_labels=("auth-log", "support-note"),
    )
    print(validate_request(request))


if __name__ == "__main__":
    main()
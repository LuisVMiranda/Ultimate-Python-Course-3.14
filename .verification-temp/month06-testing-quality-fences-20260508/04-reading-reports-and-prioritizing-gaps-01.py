from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CoverageGap:
    file_path: str
    line: int
    kind: str
    description: str


def prioritize_gap(gap: CoverageGap) -> str:
    high_risk_kinds = {"validation", "security", "privacy", "money", "error"}
    medium_risk_kinds = {"boundary", "state", "serialization"}

    if gap.kind in high_risk_kinds:
        return "high"
    if gap.kind in medium_risk_kinds:
        return "medium"
    return "low"


def make_review_note(gap: CoverageGap) -> str:
    priority = prioritize_gap(gap)
    return (
        f"{priority.upper()}: {gap.file_path}:{gap.line} has untested "
        f"{gap.kind} behavior - {gap.description}"
    )


def test_prioritizes_privacy_gap_as_high() -> None:
    gap = CoverageGap(
        "support/reporting.py",
        42,
        "privacy",
        "redaction branch does not run in tests",
    )

    assert prioritize_gap(gap) == "high"
    assert "redaction" in make_review_note(gap)


def test_prioritizes_display_gap_as_low() -> None:
    gap = CoverageGap("support/demo.py", 10, "display", "demo banner not tested")

    assert prioritize_gap(gap) == "low"

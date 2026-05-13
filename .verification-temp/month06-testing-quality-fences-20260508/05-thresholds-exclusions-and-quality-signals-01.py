from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class QualitySnapshot:
    line_coverage: float
    branch_coverage: float
    high_risk_gaps: int
    weak_assertion_notes: int


def evaluate_quality_gate(snapshot: QualitySnapshot) -> str:
    if snapshot.high_risk_gaps > 0:
        return "block: high-risk coverage gaps need review"
    if snapshot.weak_assertion_notes > 2:
        return "block: assertions need strengthening"
    if snapshot.line_coverage < 85.0:
        return "block: line coverage below team floor"
    if snapshot.branch_coverage < 75.0:
        return "review: branch coverage below target"
    return "pass: coverage signals are acceptable"


def test_blocks_high_risk_gap_even_with_high_coverage() -> None:
    snapshot = QualitySnapshot(
        line_coverage=98.0,
        branch_coverage=92.0,
        high_risk_gaps=1,
        weak_assertion_notes=0,
    )

    assert evaluate_quality_gate(snapshot).startswith("block")


def test_passes_when_signals_are_healthy() -> None:
    snapshot = QualitySnapshot(
        line_coverage=90.0,
        branch_coverage=80.0,
        high_risk_gaps=0,
        weak_assertion_notes=1,
    )

    assert evaluate_quality_gate(snapshot) == "pass: coverage signals are acceptable"

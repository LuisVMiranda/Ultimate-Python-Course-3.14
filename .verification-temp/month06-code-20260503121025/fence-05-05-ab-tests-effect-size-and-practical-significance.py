from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentGroup:
    name: str
    visitors: int
    conversions: int


@dataclass(frozen=True)
class LiftReport:
    baseline_rate: float
    variant_rate: float
    absolute_lift: float
    relative_lift: float
    practical_note: str


def validate_group(group: ExperimentGroup) -> None:
    if group.visitors <= 0:
        raise ValueError(f"{group.name} visitors must be positive.")
    if group.conversions < 0:
        raise ValueError(f"{group.name} conversions cannot be negative.")
    if group.conversions > group.visitors:
        raise ValueError(f"{group.name} conversions cannot exceed visitors.")


def conversion_rate(group: ExperimentGroup) -> float:
    validate_group(group)
    return group.conversions / group.visitors


def compare_lift(
    baseline: ExperimentGroup,
    variant: ExperimentGroup,
    minimum_practical_lift: float = 0.01,
) -> LiftReport:
    baseline_rate = conversion_rate(baseline)
    variant_rate = conversion_rate(variant)
    absolute_lift = variant_rate - baseline_rate
    relative_lift = absolute_lift / baseline_rate if baseline_rate else 0.0

    if abs(absolute_lift) < minimum_practical_lift:
        note = "Observed lift is below the practical threshold."
    elif absolute_lift > 0:
        note = "Variant may be practically useful if guardrail metrics are healthy."
    else:
        note = "Variant underperformed the baseline by the practical threshold."

    return LiftReport(
        baseline_rate=round(baseline_rate, 4),
        variant_rate=round(variant_rate, 4),
        absolute_lift=round(absolute_lift, 4),
        relative_lift=round(relative_lift, 4),
        practical_note=note,
    )


if __name__ == "__main__":
    current = ExperimentGroup("A-current", visitors=1200, conversions=144)
    new_flow = ExperimentGroup("B-new-flow", visitors=1180, conversions=158)
    print(compare_lift(current, new_flow))

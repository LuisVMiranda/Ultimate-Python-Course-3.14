from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureRisk:
    name: str
    likelihood: int
    impact: int
    confidence_gap: int
    sensitive_data: bool = False


@dataclass(frozen=True)
class TestPriority:
    feature: str
    score: int
    suggested_focus: str


def validate_score(value: int, field_name: str) -> None:
    if value < 1 or value > 5:
        raise ValueError(f"{field_name} must be between 1 and 5")


def calculate_risk_score(feature: FeatureRisk) -> int:
    validate_score(feature.likelihood, "likelihood")
    validate_score(feature.impact, "impact")
    validate_score(feature.confidence_gap, "confidence_gap")

    base_score = feature.likelihood * feature.impact + feature.confidence_gap
    if feature.sensitive_data:
        return base_score + 5
    return base_score


def suggest_focus(feature: FeatureRisk) -> str:
    if feature.sensitive_data:
        return "privacy and permission tests"
    if feature.impact >= 4:
        return "critical workflow and regression tests"
    if feature.confidence_gap >= 4:
        return "exploratory checks and edge examples"
    return "basic unit checks"


def prioritize_features(features: list[FeatureRisk]) -> list[TestPriority]:
    priorities = [
        TestPriority(
            feature=feature.name,
            score=calculate_risk_score(feature),
            suggested_focus=suggest_focus(feature),
        )
        for feature in features
    ]
    return sorted(priorities, key=lambda item: item.score, reverse=True)


def demo() -> None:
    features = [
        FeatureRisk("export support tickets", likelihood=3, impact=5, confidence_gap=3, sensitive_data=True),
        FeatureRisk("sort public FAQ articles", likelihood=2, impact=2, confidence_gap=2),
        FeatureRisk("assign urgent tickets", likelihood=4, impact=4, confidence_gap=4),
    ]

    for priority in prioritize_features(features):
        print(f"{priority.score}: {priority.feature} -> {priority.suggested_focus}")


if __name__ == "__main__":
    demo()
from __future__ import annotations

import argparse
from dataclasses import dataclass
from enum import StrEnum


class CheckType(StrEnum):
    UNIT = "unit"
    INTEGRATION = "integration"
    CONTRACT = "contract"
    SECURITY = "security"
    EXPLORATORY = "exploratory"


@dataclass(frozen=True)
class AppFeature:
    name: str
    user_visible: bool
    handles_sensitive_data: bool
    likelihood: int
    impact: int
    confidence_gap: int


@dataclass(frozen=True)
class PlannedCheck:
    feature: str
    check_type: CheckType
    priority: int
    purpose: str


def validate_rating(value: int, field_name: str) -> None:
    if value < 1 or value > 5:
        raise ValueError(f"{field_name} must be between 1 and 5")


def feature_priority(feature: AppFeature) -> int:
    validate_rating(feature.likelihood, "likelihood")
    validate_rating(feature.impact, "impact")
    validate_rating(feature.confidence_gap, "confidence_gap")

    priority = feature.likelihood * feature.impact + feature.confidence_gap
    if feature.user_visible:
        priority += 2
    if feature.handles_sensitive_data:
        priority += 5
    return priority


def plan_checks_for_feature(feature: AppFeature) -> list[PlannedCheck]:
    priority = feature_priority(feature)
    checks = [
        PlannedCheck(
            feature=feature.name,
            check_type=CheckType.UNIT,
            priority=priority,
            purpose="verify core rules with fast feedback",
        )
    ]

    if feature.user_visible:
        checks.append(
            PlannedCheck(
                feature=feature.name,
                check_type=CheckType.INTEGRATION,
                priority=priority,
                purpose="verify the user-facing path connects correctly",
            )
        )

    if feature.handles_sensitive_data:
        checks.append(
            PlannedCheck(
                feature=feature.name,
                check_type=CheckType.SECURITY,
                priority=priority + 2,
                purpose="verify permissions and redacted public messages",
            )
        )

    if feature.confidence_gap >= 4:
        checks.append(
            PlannedCheck(
                feature=feature.name,
                check_type=CheckType.EXPLORATORY,
                priority=priority,
                purpose="explore unclear edge cases with a charter",
            )
        )

    return checks


def build_test_plan(features: list[AppFeature]) -> list[PlannedCheck]:
    planned: list[PlannedCheck] = []
    for feature in features:
        planned.extend(plan_checks_for_feature(feature))
    return sorted(planned, key=lambda check: (check.priority, check.feature), reverse=True)


def format_plan(checks: list[PlannedCheck]) -> str:
    lines = ["Test Plan", "========="]
    for index, check in enumerate(checks, start=1):
        lines.append(
            f"{index}. [{check.priority}] {check.feature} - {check.check_type.value}: {check.purpose}"
        )
    return "\n".join(lines)


def sample_features() -> list[AppFeature]:
    return [
        AppFeature(
            name="submit urgent support ticket",
            user_visible=True,
            handles_sensitive_data=True,
            likelihood=4,
            impact=5,
            confidence_gap=4,
        ),
        AppFeature(
            name="search public help articles",
            user_visible=True,
            handles_sensitive_data=False,
            likelihood=2,
            impact=2,
            confidence_gap=2,
        ),
        AppFeature(
            name="export manager audit report",
            user_visible=False,
            handles_sensitive_data=True,
            likelihood=3,
            impact=5,
            confidence_gap=3,
        ),
    ]


def run_demo() -> int:
    print(format_plan(build_test_plan(sample_features())))
    return 0


def test_sensitive_feature_gets_security_check() -> None:
    feature = AppFeature("export notes", False, True, 3, 5, 3)

    checks = plan_checks_for_feature(feature)

    assert CheckType.SECURITY in {check.check_type for check in checks}


def test_user_visible_feature_gets_integration_check() -> None:
    feature = AppFeature("submit ticket", True, False, 3, 4, 2)

    checks = plan_checks_for_feature(feature)

    assert CheckType.INTEGRATION in {check.check_type for check in checks}


def test_high_confidence_gap_gets_exploratory_check() -> None:
    feature = AppFeature("new routing rule", False, False, 2, 3, 4)

    checks = plan_checks_for_feature(feature)

    assert CheckType.EXPLORATORY in {check.check_type for check in checks}


def test_invalid_rating_is_rejected() -> None:
    feature = AppFeature("bad score", False, False, 0, 3, 3)

    try:
        feature_priority(feature)
    except ValueError as error:
        assert str(error) == "likelihood must be between 1 and 5"
    else:
        raise AssertionError("invalid rating should be rejected")


def test_plan_orders_high_priority_first() -> None:
    checks = build_test_plan(sample_features())

    assert checks[0].feature == "submit urgent support ticket"
    assert checks[0].priority >= checks[-1].priority


def test_format_plan_uses_public_text_only() -> None:
    plan = format_plan(build_test_plan(sample_features()))

    assert "token" not in plan.lower()
    assert "password" not in plan.lower()
    assert "C:\\" not in plan
    assert "/home/" not in plan


def run_tests() -> int:
    import pytest

    return pytest.main([__file__])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Test plan capstone")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args(argv)
    if args.test:
        return run_tests()
    return run_demo()


if __name__ == "__main__":
    raise SystemExit(main())
# Test Plan For App Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local test-plan generator for a small app.
- Prioritize tests by feature risk and data sensitivity.
- Include unit, integration, contract, security, and exploratory checks.
- Run the capstone in demo mode or explicit test mode.

## 🧠 Layman Explanation

This capstone is a planning desk for a fictional support-ticket app. Instead of writing random tests, you will describe the features, score their risks, and generate a practical test plan.

The plan is not a replacement for judgment. It is a structured draft that helps a team talk about what to test first.

> Key mental model: a good test plan makes priorities visible before the team spends time.

## 🌍 Why This Matters

Small teams often skip strategy because it feels slower than writing tests immediately. That shortcut can leave the riskiest behavior under-tested. A lightweight test plan helps teams decide which checks belong in the first implementation, which can wait, and which need human exploratory review.

This capstone stays safe and local:

- No live services.
- No real users.
- No secrets.
- No real private data.
- No filesystem scanning.
- No shell execution from the lesson code.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Professional Habit |
|---|---|---|
| `AppFeature` | Describes feature risk | Make assumptions explicit |
| `PlannedCheck` | Describes one check | Connect test type to purpose |
| Risk score | Sorts work | Spend effort where failure hurts |
| Security check | Protects sensitive boundary | Include privacy by default |
| `--test` mode | Runs local verification | Keep demo and tests separate |

The capstone uses ordinary Python and `pytest` for local checks. It produces a readable plan that can be pasted into an issue, pull request, or project README after review.

## 💻 Complete Capstone

Save this as `test_plan_capstone.py`. Run the demo with `python test_plan_capstone.py`. Run tests with `python test_plan_capstone.py --test`.

```python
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
```

## ⚠️ Common Mistakes

- Generating a plan and treating it as unquestionable.
- Forgetting security and privacy checks for sensitive data.
- Giving every feature the same test depth.
- Writing exploratory tasks without a clear charter.
- Letting the plan mention real tokens, passwords, paths, or customer records.

## 💡 Reminder

A test plan is useful when it explains priorities clearly enough for another person to challenge them.

## 🧼 Clean-Code Lens

- Keep risk scoring small and inspectable.
- Use enums for check types instead of fragile strings.
- Validate ratings before sorting.
- Separate planning logic from printing.
- Keep `--test` explicit so demo mode stays beginner-friendly.

## 🧪 Practice Tasks

1. Add a `CONTRACT` check for features that exchange JSON with another service.
2. Add an `owner` field to `PlannedCheck`.
3. Change the priority formula and explain the tradeoff.
4. Add a fictional feature for closing duplicate tickets.
5. Write a test that confirms sensitive features have the highest average priority.

## ✅ Knowledge Check

1. Why does the capstone add security checks for sensitive features?
2. Why does a user-visible feature receive an integration check?
3. Why are ratings validated before scoring?
4. Why is `format_plan()` separate from `build_test_plan()`?
5. What should a team do before accepting a generated test plan?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: privacy, permissions, redaction, data exposure
END

CHECK 2
BEGIN
  KEYWORDS: workflow, connected pieces, user confidence
END

CHECK 3
BEGIN
  KEYWORDS: bad input, misleading priority, explicit error
END

CHECK 4
BEGIN
  KEYWORDS: separation of concerns, testable planning logic
END

CHECK 5
BEGIN
  KEYWORDS: review assumptions, adjust risks, team judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Test strategy is a practical prioritization tool.
- Risk, visibility, and sensitive data should shape test depth.
- Generated plans need human review.
- A capstone can be local, safe, realistic, and professionally useful.

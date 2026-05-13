from __future__ import annotations

import pytest


def decide_review_lane(score: int, has_private_data: bool, is_new_customer: bool) -> str:
    if not 0 <= score <= 100:
        raise ValueError("score must be from 0 to 100")
    if has_private_data:
        return "privacy-review"
    if score < 50:
        return "manual-review"
    if score < 80 and is_new_customer:
        return "starter-review"
    return "auto-approve"


@pytest.mark.parametrize(
    ("score", "has_private_data", "is_new_customer", "expected"),
    [
        pytest.param(90, True, False, "privacy-review", id="privacy-overrides-score"),
        pytest.param(40, False, False, "manual-review", id="low-score"),
        pytest.param(65, False, True, "starter-review", id="new-customer-mid-score"),
        pytest.param(95, False, False, "auto-approve", id="strong-standard-case"),
    ],
)
def test_decide_review_lane(
    score: int,
    has_private_data: bool,
    is_new_customer: bool,
    expected: str,
) -> None:
    assert decide_review_lane(score, has_private_data, is_new_customer) == expected


@pytest.mark.parametrize("score", [-1, 101])
def test_rejects_scores_outside_allowed_range(score: int) -> None:
    with pytest.raises(ValueError, match="0 to 100"):
        decide_review_lane(score, False, False)

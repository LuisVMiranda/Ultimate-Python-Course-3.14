# Branch Coverage And Decision Gaps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain branch coverage in plain language.
- Use parametrized tests to cover decision outcomes.
- Find missing combinations without writing noisy tests.
- Keep coverage work tied to real risk.

## 🧠 Layman Explanation

Branch coverage asks whether each decision went both ways. If your code says "if this, do A; otherwise, do B," branch coverage wants evidence for A and B.

It is like checking both doors in a hallway. Opening one door proves that the hallway exists, not that the other room is safe.

> Key mental model: branch coverage checks the turns, not just the road.

## 🌍 Why This Matters

Decision gaps cause many regressions. A refactor may keep the common path working while quietly breaking empty input, a deny rule, a fallback, or a warning condition.

Branch coverage is not a replacement for thinking. It is a way to make hidden choices visible during review.

## 📚 Concept Walkthrough

| Decision | Useful Test Question | Risk If Missed |
|---|---|---|
| `if missing_value` | Does the fallback work? | Crash or misleading output |
| `if permission_denied` | Is access blocked safely? | Privacy or authorization bug |
| `if retries_left` | Does failure stop cleanly? | Infinite loop or noisy service |
| `if amount == cutoff` | Is the boundary correct? | Off-by-one business bug |

Parametrized tests are useful when one behavior rule has several examples. They keep the suite compact while preserving readable scenarios.

## 💻 Code Example

```python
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
```

This does not test every possible combination. It tests the combinations that prove each important decision outcome. That is usually better than a large table with many duplicates and no clear risk story.

## ⚠️ Common Mistakes

- Confusing branch coverage with testing every possible input combination.
- Writing a giant parametrized table with unclear scenario IDs.
- Missing the override rule because a lower-priority branch already passed.
- Testing invalid values without checking the exception message.
- Ignoring privacy-related branches because they are rare.

## 💡 Reminder

Branch coverage is strongest when each scenario has a reason.

## 🧼 Clean-Code Lens

- Put higher-priority safety decisions early and test that they override later rules.
- Use `pytest.param(..., id="clear-scenario")` when the reason matters.
- Keep validation rules explicit.
- Avoid repeating equivalent cases only to inflate counts.
- Review decision order as part of test design.

## 🧪 Practice Tasks

1. Add a test for score `50`.
2. Add a test for score `80` with a new customer.
3. Explain why private data should override a high score.
4. Remove one duplicate scenario if you add too many.
5. Write a one-paragraph risk note for the branch with private data.

## ✅ Knowledge Check

1. What does branch coverage ask that line coverage does not?
2. Why are scenario IDs helpful in parametrized tests?
3. Which branch should override every score-based branch in the example?
4. Why is testing every combination not always the best goal?
5. What makes score `50` or `80` a boundary case?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: decision outcomes, true path, false path
END

CHECK 2
BEGIN
  KEYWORDS: readable failure, scenario purpose
END

CHECK 3
BEGIN
  KEYWORDS: private data, privacy-review, safety first
END

CHECK 4
BEGIN
  KEYWORDS: duplicate evidence, risk-based selection
END

CHECK 5
BEGIN
  KEYWORDS: cutoff, less-than comparison, exact value
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: control flow](https://docs.python.org/3.14/tutorial/controlflow.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Coverage.py documentation: branch coverage](https://coverage.readthedocs.io/en/latest/branch.html)
- [Official pytest documentation: parametrization](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## 🧭 Takeaways

- Branch coverage reveals decision outcomes.
- Parametrization keeps related examples organized.
- Safety and privacy branches deserve direct tests.
- The best coverage work is risk-based, not exhaustive for its own sake.

# Line Coverage And Untested Branches

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain line coverage and branch-shaped gaps.
- Spot code that runs only for special cases.
- Add tests for normal, boundary, and invalid paths.
- Keep test names tied to behavior.

## 🧠 Layman Explanation

Line coverage asks, "Did this instruction get used while the tests ran?" That is useful, but programs make decisions. When an `if` statement chooses one path, the other path may remain untouched.

Think of a building inspection. Walking through the lobby is not the same as checking every emergency exit.

> Key mental model: a line can be nearby without the risky path being tested.

## 🌍 Why This Matters

Many production bugs live in less common branches: empty input, invalid values, permission refusals, retry exhaustion, or "nothing to process" cases. Coverage reports help you notice those branches before users do.

In quality work, you usually begin with line coverage because it is easy to understand. Then you read the code and ask which decisions still lack test evidence.

## 📚 Concept Walkthrough

| Branch Type | Example | Why It Matters |
|---|---|---|
| Normal path | Valid list with items | Confirms expected behavior |
| Empty path | No items | Prevents crashes and misleading totals |
| Invalid path | Bad status or missing value | Protects callers from silent corruption |
| Boundary path | Exactly at the cutoff | Prevents off-by-one logic mistakes |

Line coverage can show that a function was entered. It does not guarantee that every meaningful outcome was tested.

## 💻 Code Example

This example classifies support tickets. The tests should cover the paths that affect priority.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    minutes_waiting: int
    customer_tier: str
    has_security_keyword: bool


def classify_ticket(ticket: Ticket) -> str:
    if ticket.minutes_waiting < 0:
        raise ValueError("minutes_waiting cannot be negative")
    if ticket.has_security_keyword:
        return "security-review"
    if ticket.customer_tier == "enterprise" and ticket.minutes_waiting >= 30:
        return "urgent"
    if ticket.minutes_waiting >= 120:
        return "aged"
    return "normal"


def test_security_keyword_wins() -> None:
    ticket = Ticket("T-1", 5, "standard", True)

    assert classify_ticket(ticket) == "security-review"


def test_enterprise_waiting_ticket_is_urgent() -> None:
    ticket = Ticket("T-2", 45, "enterprise", False)

    assert classify_ticket(ticket) == "urgent"


def test_standard_ticket_defaults_to_normal() -> None:
    ticket = Ticket("T-3", 20, "standard", False)

    assert classify_ticket(ticket) == "normal"
```

The example still needs tests for the aged branch, the exact enterprise boundary, and negative waiting time. Those are meaningful gaps because they protect behavior a real support queue depends on.

## ⚠️ Common Mistakes

- Testing only the first branch that comes to mind.
- Forgetting boundaries such as `29`, `30`, `119`, and `120`.
- Testing invalid input only after a production bug appears.
- Writing one huge test that hides which branch failed.
- Naming tests after code lines instead of behavior.

## 💡 Reminder

When a function has decisions, list the important outcomes before deciding that coverage is enough.

## 🧼 Clean-Code Lens

- Keep branch conditions readable.
- Prefer one focused assertion topic per test.
- Use dataclasses or simple fixtures to make scenarios clear.
- Test validation before business classification.
- Avoid hard-to-read boolean puzzles in production code and tests.

## 🧪 Practice Tasks

1. Add a test for a standard ticket waiting 120 minutes.
2. Add a test for an enterprise ticket waiting exactly 30 minutes.
3. Add a test for `minutes_waiting=-1`.
4. Rename the tests so each name describes behavior.
5. Write a short branch checklist for `classify_ticket()`.

## ✅ Knowledge Check

1. Why is line coverage not enough for code with decisions?
2. Which branch in the example handles security-sensitive behavior?
3. What boundary values matter for the urgent branch?
4. Why should invalid input get its own test?
5. What makes a test name useful during failure review?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: if paths, outcomes, unvisited branch
END

CHECK 2
BEGIN
  KEYWORDS: has_security_keyword, security-review
END

CHECK 3
BEGIN
  KEYWORDS: enterprise, 29, 30, cutoff
END

CHECK 4
BEGIN
  KEYWORDS: validation, caller contract, safe failure
END

CHECK 5
BEGIN
  KEYWORDS: behavior, scenario, expected outcome
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Coverage.py documentation: branch coverage](https://coverage.readthedocs.io/en/latest/branch.html)
- [Official pytest documentation: parametrizing tests](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## 🧭 Takeaways

- Branches represent choices users may depend on.
- Boundary values deserve direct tests.
- Validation tests are part of quality, not extra decoration.
- Clear test names make coverage gaps easier to discuss.

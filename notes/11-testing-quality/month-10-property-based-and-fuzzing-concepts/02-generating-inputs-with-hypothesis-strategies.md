# Generating Inputs With Hypothesis Strategies

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a Hypothesis strategy does.
- Generate realistic values for a small domain.
- Avoid generated inputs that do not match the problem.
- Write a property test that checks support-ticket priority rules.

## 🧠 Layman Explanation

A strategy is a recipe for test data. If you ask for "any text in the universe," the tool may give you strings your product never accepts. If you ask for "one of `low`, `normal`, `high`, or `urgent`," the generated data matches your support-ticket domain.

The skill is not just generating more data. The skill is generating the right kind of data.

> Key mental model: strategies are test-data recipes; write recipes that match the real menu.

## 🌍 Why This Matters

Generated tests can become noisy when the input space is unrealistic. A support-ticket system may need Unicode titles, blank strings, long text, and odd punctuation, but it probably should not treat random binary data as a valid title unless the code accepts bytes.

Professional teams use strategies to focus on:

- Valid domain values.
- Important invalid values.
- Boundaries around length, amount, count, and format.
- Combinations that humans forget.
- Privacy-safe fictional data.

## 📚 Concept Walkthrough

| Strategy Choice | Good Use | Risk If Misused |
|---|---|---|
| `st.text()` | Generated strings | May include cases outside the product domain |
| `st.sampled_from(...)` | Known option sets | Can hide unexpected unknown values |
| `st.integers(min_value=..., max_value=...)` | Numeric boundaries | Unrealistic ranges slow tests |
| `st.lists(...)` | Repeated fields such as tags | Huge lists can make failures noisy |
| `st.builds(...)` | Structured objects | Too much structure can hide simple bugs |

The most useful strategy is usually the smallest one that still covers meaningful variation.

## 💻 Code Example

This example uses Hypothesis to generate support-ticket priorities and check that only allowed values survive normalization.

```python
from __future__ import annotations

from hypothesis import given, strategies as st


ALLOWED_PRIORITIES = {"low", "normal", "high", "urgent"}


def normalize_priority(raw_priority: str) -> str:
    cleaned = raw_priority.strip().lower()
    if cleaned in ALLOWED_PRIORITIES:
        return cleaned
    return "normal"


valid_priority_text = st.sampled_from(["low", "normal", "high", "urgent"])
messy_priority_text = st.text(min_size=0, max_size=20)


@given(valid_priority_text)
def test_valid_priorities_survive_normalization(priority: str) -> None:
    assert normalize_priority(priority.upper()) == priority


@given(messy_priority_text)
def test_priority_normalization_always_returns_allowed_value(raw_priority: str) -> None:
    assert normalize_priority(raw_priority) in ALLOWED_PRIORITIES
```

The first test focuses on valid options. The second test allows messy strings and protects the broader rule: output must stay inside the allowed set.

## ⚠️ Common Mistakes

- Generating inputs so broad that failures are hard to interpret.
- Generating inputs so narrow that the test misses important edges.
- Using generated data that resembles real customer records.
- Forgetting invalid values when only valid strategies are written.
- Making strategies more complex than the production behavior they test.

## 💡 Reminder

Use one strategy for valid values and another for messy or invalid values when the behavior differs.

## 🧼 Clean-Code Lens

- Give strategies names when they express a domain concept.
- Keep maximum sizes small for beginner tests.
- Test output contracts, not internal branches.
- Use fictional constants and option lists.
- Avoid hidden randomness outside the property-testing tool.

## 🧪 Practice Tasks

1. Add `"blocked"` to the generated valid priority list and decide whether production code should accept it.
2. Limit messy priority text to `max_size=10` and explain the tradeoff.
3. Write a strategy for a tag list with 0 to 5 tags.
4. Add a property that normalized priority is always lowercase.
5. Write one example test for `" URGENT "`.

## ✅ Knowledge Check

1. What does a Hypothesis strategy describe?
2. Why should generated input ranges match the real domain?
3. Why might valid and invalid values need different strategies?
4. What output rule does the messy-priority property protect?
5. Why is privacy still relevant when test data is generated?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: data recipe, generated values, test arguments
END

CHECK 2
BEGIN
  KEYWORDS: useful failures, realistic behavior, less noise
END

CHECK 3
BEGIN
  KEYWORDS: accepted path, fallback path, clearer assertions
END

CHECK 4
BEGIN
  KEYWORDS: allowed set, safe default, never unknown output
END

CHECK 5
BEGIN
  KEYWORDS: fictional data, no customer records, safe logs
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: set types](https://docs.python.org/3.14/library/stdtypes.html#set-types-set-frozenset)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Hypothesis official documentation: quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis official documentation: strategies reference](https://hypothesis.readthedocs.io/en/latest/reference/strategies.html)

## 🧭 Takeaways

- Strategies define what kinds of values a property test receives.
- Realistic ranges make generated failures easier to trust.
- Property tests often need both valid-domain and messy-input strategies.
- Generated data must still be safe, fictional, and bounded.

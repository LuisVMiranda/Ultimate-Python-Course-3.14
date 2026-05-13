# Shrinking And Debugging Generated Failures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain shrinking in plain language.
- Read a minimal failing example from a generated test.
- Preserve a discovered generated failure as a regression test.
- Avoid hiding failures with broad assumptions.

## 🧠 Layman Explanation

When a generated test finds a bug, the first failing input might be huge and confusing. Shrinking is the tool's attempt to simplify that input while keeping the bug alive.

If a long title breaks your code, the tool may eventually show that the smallest useful failure is just `""` or `" "`. That tiny case is much easier to understand and fix.

> Key mental model: shrinking turns a scary generated failure into the smallest clue that still proves the bug.

## 🌍 Why This Matters

Generated testing is only useful if developers can act on failures. Professional teams need failures that are:

- Reproducible.
- Small enough to discuss in code review.
- Connected to a real rule.
- Saved as regression tests after the fix.
- Free from private or sensitive data.

Shrinking supports that workflow. It turns "the generator found something weird" into "this exact small input proves the rule was broken."

## 📚 Concept Walkthrough

| Failure Stage | Developer Question | Good Response |
|---|---|---|
| Generated failure appears | What rule failed? | Read the assertion first |
| Tool shrinks input | What is the smallest failing clue? | Copy only fictional/minimal data |
| Bug is fixed | How do we remember it? | Add a named regression test |
| Property stays | What broader rule remains protected? | Keep the property test |

Shrinking does not remove the need to think. It helps you see the smallest shape of the problem.

## 💻 Code Example

This example shows a realistic pattern: a property test plus a named regression test for a discovered blank-title bug.

```python
from __future__ import annotations

from hypothesis import given, strategies as st


def make_ticket_slug(title: str) -> str:
    words = title.strip().lower().split()
    if not words:
        return "untitled"
    slug = "-".join(words)[:40].strip("-")
    return slug or "untitled"


@given(st.text(max_size=80))
def test_ticket_slug_is_never_empty(title: str) -> None:
    slug = make_ticket_slug(title)

    assert slug
    assert slug == slug.strip("-")
    assert len(slug) <= 40


def test_blank_title_regression_uses_untitled_slug() -> None:
    assert make_ticket_slug("   ") == "untitled"
```

If an older version returned `""` for blank titles, a generated test could shrink the failure to a tiny blank string. The regression test gives that bug a human-readable name.

## ⚠️ Common Mistakes

- Fixing only the minimal example while ignoring the broader property.
- Deleting the generated test after adding a regression test.
- Copying huge generated data into the repository without reducing it.
- Using assumptions to discard every inconvenient case.
- Treating a shrunk failure as unrealistic before checking the product rule.

## 💡 Reminder

When a generated test fails, read the rule, keep the smallest useful case, and name the regression.

## 🧼 Clean-Code Lens

- Keep failure messages public and domain-focused.
- Save minimal fictional examples, not large generated blobs.
- Make fallback behavior explicit for empty or malformed inputs.
- Keep regression tests readable enough for future maintainers.
- Use assumptions sparingly; prefer strategies that generate the right shape.

## 🧪 Practice Tasks

1. Change the fallback slug from `"untitled"` to `"missing-title"` and update the regression name.
2. Add a property that slugs contain no spaces.
3. Add an example for `"Password Reset"` producing `"password-reset"`.
4. Describe why a 10,000-character copied failure would be hard to review.
5. Write a note explaining when a shrunk blank string is a valid product case.

## ✅ Knowledge Check

1. What is shrinking?
2. Why should a discovered failure become a named regression test?
3. Why should the broader property usually remain after the regression is added?
4. What is risky about broad `assume()` usage?
5. What bug does the blank-title regression protect against?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: simplify input, same failure, minimal clue
END

CHECK 2
BEGIN
  KEYWORDS: readable history, bug memory, future review
END

CHECK 3
BEGIN
  KEYWORDS: many inputs, broader rule, prevent nearby bugs
END

CHECK 4
BEGIN
  KEYWORDS: discards cases, hides bugs, slow/noisy tests
END

CHECK 5
BEGIN
  KEYWORDS: blank title, nonempty slug, fallback
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Hypothesis official documentation: quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis official documentation: settings](https://hypothesis.readthedocs.io/en/latest/reference/api.html#hypothesis.settings)

## 🧭 Takeaways

- Shrinking makes generated failures easier to understand.
- Minimal failing examples should be turned into clear regression tests.
- Properties and regressions work together: one explores broadly, the other documents a known bug.
- Generated failure handling must stay privacy-safe and reviewable.

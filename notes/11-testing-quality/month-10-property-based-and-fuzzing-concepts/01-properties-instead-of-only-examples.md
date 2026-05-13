# Properties Instead Of Only Examples

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain property-based testing in everyday language.
- Identify rules that should hold for many inputs.
- Compare example tests with property tests.
- Write a small property-style test for a support-ticket helper.

## 🧠 Layman Explanation

An example test checks one receipt: "If the ticket title is `Payment failed`, the normalized title should be `Payment failed`." A property test checks the store policy: "No matter what title arrives, the normalized title should never have leading or trailing spaces, and it should never be empty unless the input was empty."

Example tests are like checking a few doors in a building. Property tests are like writing a rule for every door and asking a tool to try many doors for you.

> Key mental model: an example says "this one case works"; a property says "this rule should keep working across many cases."

## 🌍 Why This Matters

Professional software receives messy inputs: names, dates, ticket titles, tags, filenames, CSV rows, JSON payloads, and form fields. Teams cannot manually write an example for every possible spelling, blank, punctuation mark, or boundary value.

Property-based tests help when code has durable rules:

- Sorting should not lose items.
- Normalization should be idempotent.
- A parser should either return valid data or a clear error.
- A formatter should not leak private fields.
- A validator should reject values outside the domain.

They do not replace normal tests. They add a wider safety net around behavior that must remain true.

## 📚 Concept Walkthrough

| Testing Style | What You Choose | What The Test Checks |
|---|---|---|
| Example test | Specific input and expected output | One known behavior |
| Table-driven test | Several named examples | A small set of important cases |
| Property test | A rule and generated inputs | A behavior that should hold broadly |
| Regression test | A previously failing input | A known bug does not return |

Good properties are not vague. "The function works" is not a property. "The normalized title is stripped, spaces are collapsed, and length is capped" is testable.

## 💻 Code Example

This example uses simple loops first so you can see the idea before using a property-testing library.

```python
from __future__ import annotations


def normalize_title(raw_title: str, max_length: int = 60) -> str:
    words = raw_title.strip().split()
    normalized = " ".join(words)
    return normalized[:max_length]


def generated_titles() -> list[str]:
    return [
        "",
        "   Payment failed   ",
        "Password      reset request",
        "\nRefund needed\t",
        "A" * 100,
        "Status: delayed!!!",
    ]


def test_normalized_titles_are_stripped_and_capped() -> None:
    for raw_title in generated_titles():
        normalized = normalize_title(raw_title)

        assert normalized == normalized.strip()
        assert "  " not in normalized
        assert len(normalized) <= 60


if __name__ == "__main__":
    test_normalized_titles_are_stripped_and_capped()
    print("property-style checks passed")
```

The loop is not full property-based testing yet, but the test already thinks like a property: it checks a rule against many inputs.

## ⚠️ Common Mistakes

- Writing a property so broad that it cannot fail.
- Forgetting important example tests after adding generated checks.
- Testing implementation details instead of visible behavior.
- Allowing generated data to include real private information.
- Treating a property-testing tool as proof that no bug remains.

## 💡 Reminder

Start with the business rule in plain English, then convert that rule into assertions.

## 🧼 Clean-Code Lens

- Keep the function under test small and deterministic.
- Name properties after the rule they protect.
- Separate input normalization from printing, file access, or network calls.
- Keep generated values inside the domain you can explain.
- Turn surprising failures into named regression tests.

## 🧪 Practice Tasks

1. Add a generated title that contains tabs between words.
2. Add a property assertion that the result is a `str`.
3. Add a `max_length=10` check and verify the cap still holds.
4. Write one traditional example test for `"  urgent login issue  "`.
5. Describe one property for a tag-normalization function.

## ✅ Knowledge Check

1. What is the difference between an example test and a property test?
2. Why should property tests not replace named regression tests?
3. What makes "the function works" a weak property?
4. Why should generated data avoid private real-world values?
5. What property does the code example check about whitespace?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: specific case, general rule, many inputs
END

CHECK 2
BEGIN
  KEYWORDS: bug memory, readable history, known edge case
END

CHECK 3
BEGIN
  KEYWORDS: not measurable, no assertion, unclear behavior
END

CHECK 4
BEGIN
  KEYWORDS: privacy, repeatability, fictional fixtures
END

CHECK 5
BEGIN
  KEYWORDS: strip edges, collapse spaces, capped length
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Hypothesis official documentation: quickstart](https://hypothesis.readthedocs.io/en/latest/quickstart.html)
- [Hypothesis official documentation: tutorials](https://hypothesis.readthedocs.io/en/latest/tutorial/index.html)

## 🧭 Takeaways

- Property tests describe rules that should hold across many inputs.
- Example tests still matter because they document named expectations.
- The best properties come from domain behavior, not from tool excitement.
- Generated checks are strongest when the code under test is deterministic and side-effect-light.

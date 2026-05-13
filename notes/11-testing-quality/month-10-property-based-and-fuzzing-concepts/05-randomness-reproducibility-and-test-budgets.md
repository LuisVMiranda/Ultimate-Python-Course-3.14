# Randomness, Reproducibility, And Test Budgets

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why generated tests need runtime budgets.
- Use deterministic random generation for simple local checks.
- Avoid security misuse of pseudo-random values.
- Recognize performance and concurrency concerns in generated tests.

## 🧠 Layman Explanation

Generated tests are useful because they try more cases than a person would type. But "more" is not automatically better. A test that tries millions of cases every commit may be too slow for the team to run. A test that changes every time without a way to reproduce failure can become frustrating.

Good generated tests have a budget: enough cases to be useful, small enough to run regularly, and repeatable enough to debug.

> Key mental model: generated testing should be curious, not reckless.

## 🌍 Why This Matters

Professional teams need checks that developers actually run. If generated tests are slow, flaky, or impossible to reproduce, people start skipping them.

You need to think about:

- How many generated examples run by default.
- Whether failures can be reproduced.
- Whether randomness is for testing or for security.
- Whether parallel tests share random state.
- Whether the input size is bounded.

Python's `random` module is useful for simulations and deterministic local test data, but it is not for secrets or cryptographic tokens. For property-based tests, let the property-testing tool manage its own generation unless you have a clear reason.

## 📚 Concept Walkthrough

| Concern | Practical Question | Beginner Habit |
|---|---|---|
| Reproducibility | Can I rerun the failure? | Use seeds or the tool's reported example |
| Budget | How much work should run in CI? | Keep example counts and sizes modest |
| Security | Is this random value a secret? | Use `secrets`, not `random`, for secrets |
| Performance | Will generation dominate runtime? | Bound sizes and keep tests focused |
| Concurrency | Do workers share random state? | Avoid shared mutable generators in parallel tests |

The goal is not to make every test tiny. The goal is to make the default test suite useful, predictable, and worth running.

## 💻 Code Example

This example uses a seeded `random.Random` instance for a tiny deterministic local robustness check. It does not generate secrets, call networks, or depend on global random state.

```python
from __future__ import annotations

import random
import string


SAFE_ALPHABET = string.ascii_letters + string.digits + " -_"


def normalize_tag(raw_tag: str) -> str:
    cleaned = raw_tag.strip().lower().replace(" ", "-")
    normalized = "".join(character for character in cleaned if character.isalnum() or character == "-")
    return normalized[:24].strip("-")


def make_generated_tags(seed: int, count: int, max_length: int) -> list[str]:
    generator = random.Random(seed)
    tags: list[str] = []
    for _ in range(count):
        length = generator.randint(0, max_length)
        tag = "".join(generator.choice(SAFE_ALPHABET) for _ in range(length))
        tags.append(tag)
    return tags


def test_generated_tags_normalize_within_budget() -> None:
    for raw_tag in make_generated_tags(seed=2026, count=25, max_length=40):
        normalized = normalize_tag(raw_tag)

        assert len(normalized) <= 24
        assert normalized == normalized.strip("-")
        assert all(character.isalnum() or character == "-" for character in normalized)


if __name__ == "__main__":
    test_generated_tags_normalize_within_budget()
    print("deterministic generated tag checks passed")
```

This is not a replacement for Hypothesis. It is a useful teaching pattern for budgeted generated inputs and reproducible local checks.

## ⚠️ Common Mistakes

- Using pseudo-random values as passwords, tokens, or secrets.
- Letting generated tests run with unbounded input sizes.
- Sharing a mutable random generator across parallel tests.
- Increasing generated example counts to hide weak properties.
- Failing to save the exact input that exposed a bug.

## 💡 Reminder

Generated checks should be bounded by count, size, and purpose.

## 🧼 Clean-Code Lens

- Use local `random.Random(seed)` instances for deterministic teaching examples.
- Keep security randomness separate from test-data randomness.
- Avoid global mutable random state in tests that may run concurrently.
- Keep generated strings small unless the lesson is specifically about size limits.
- Record discovered edge cases as named examples.

## 🧪 Practice Tasks

1. Change the seed and observe that the generated tags change.
2. Increase `count` from 25 to 100 and explain the runtime tradeoff.
3. Add punctuation to `SAFE_ALPHABET` and check that normalization still filters it.
4. Write a named regression test for an input of `" --- "`.
5. Explain when `secrets` would be more appropriate than `random`.

## ✅ Knowledge Check

1. Why do generated tests need a budget?
2. Why does the example use `random.Random(seed)` instead of global `random.choice()`?
3. Why is Python's `random` module not appropriate for secrets?
4. What concurrency risk can appear with shared random state?
5. Why should discovered generated failures be saved as explicit tests?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: runtime, CI, useful default, bounded work
END

CHECK 2
BEGIN
  KEYWORDS: reproducible sequence, isolated generator, debug failure
END

CHECK 3
BEGIN
  KEYWORDS: deterministic, cryptographic unsuitability, use secrets
END

CHECK 4
BEGIN
  KEYWORDS: shared state, parallel tests, contention, flaky order
END

CHECK 5
BEGIN
  KEYWORDS: bug memory, regression, readable review
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: random](https://docs.python.org/3.14/library/random.html)
- [Official Python 3.14 documentation: secrets](https://docs.python.org/3.14/library/secrets.html)
- [Official Python 3.14 documentation: string](https://docs.python.org/3.14/library/string.html)
- [Hypothesis official documentation: settings](https://hypothesis.readthedocs.io/en/latest/reference/api.html#hypothesis.settings)
- [Hypothesis official documentation: reproducibility](https://hypothesis.readthedocs.io/en/latest/reproducibility.html)

## 🧭 Takeaways

- Generated testing needs limits so the suite stays useful.
- Reproducibility matters when a generated failure must be debugged.
- `random` is acceptable for deterministic teaching data, not for secrets.
- Performance and concurrency concerns grow when generated tests become larger or parallel.

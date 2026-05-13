# Test Suite, Documentation, and Portfolio Polish

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose high-value tests for a finance capstone.
- Write documentation that explains usage, limits, and verification.
- Present the project as portfolio evidence without overclaiming.
- Connect tests, README content, and code review expectations.

## 🧠 Layman Explanation

Polish is not decoration. In a finance capstone, polish means a reviewer can run the project, understand its limits, and see evidence that important behavior is tested.

The README and tests are part of the product. They tell the reviewer how seriously the learner handled correctness and risk.

> Key mental model: a portfolio project is not finished until another person can review it without guessing.

## 🌍 Why This Matters

Hiring managers and technical reviewers rarely have time to reverse-engineer a project from scratch. They look for signals: a clear README, realistic examples, deterministic tests, safe fixtures, and honest statements about what the project is not.

| Artifact | Reviewer Question It Answers |
|---|---|
| README | What does this project do, and how do I run it? |
| Tests | What behavior is protected? |
| Fixtures | Is the data fictional and repeatable? |
| Notices | What claims is the learner avoiding? |
| Code organization | Can I inspect one module at a time? |

## 📚 Concept Walkthrough

| Test Type | Example | Why It Matters |
|---|---|---|
| Money invariant | Totals use `Decimal` cents | Prevents silent rounding drift |
| Import validation | Missing fields are rejected | Prevents bad data from becoming reports |
| Reconciliation | Missing and mismatched references are found | Protects review workflow |
| Audit chain | Modified events raise warnings | Protects traceability |
| Privacy leak | Raw notes do not appear in reports | Protects sensitive output |

Documentation should mirror the same boundaries. If the tests prove only local educational behavior, the README should say that plainly.

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from decimal import Decimal


def total_cents(values: list[Decimal]) -> Decimal:
    return sum(values, Decimal("0.00")).quantize(Decimal("0.01"))


def minimized_report_text(report: dict[str, object]) -> str:
    return repr(report)


class PortfolioPolishTests(unittest.TestCase):
    def test_total_uses_decimal_values(self) -> None:
        values = [Decimal("10.10"), Decimal("-2.05"), Decimal("0.005").quantize(Decimal("0.01"))]

        self.assertEqual(total_cents(values), Decimal("8.05"))

    def test_report_excludes_private_fields(self) -> None:
        report = {
            "schema_version": 1,
            "transaction_count": 2,
            "finding_count": 1,
            "privacy_notice": "Private notes are excluded.",
        }

        text = minimized_report_text(report)

        self.assertNotIn("account_label", text)
        self.assertNotIn("private_note", text)

    def test_readme_claims_should_stay_bounded(self) -> None:
        project_notice = "Educational portfolio evidence only; not financial advice or compliance certification."

        self.assertIn("Educational", project_notice)
        self.assertIn("not financial advice", project_notice)
        self.assertIn("not", project_notice)


if __name__ == "__main__":
    unittest.main()
```

This small suite is not enough for the final project by itself. It models the kind of assertions the final suite should contain: exact money behavior, privacy boundaries, and honest claims.

## ⚠️ Common Mistakes

- Writing a README that lists features but not limits.
- Using tests that only check "no crash" instead of business behavior.
- Putting real financial data into fixtures.
- Leaving setup steps unclear.
- Claiming the project is production-ready because tests pass.

## 💡 Reminder

The best portfolio polish makes the project easier to inspect, not louder.

## 🧼 Clean-Code Lens

- Keep tests named after the promise they protect.
- Use deterministic inputs and expected results.
- Keep README setup steps short and runnable.
- Add a limitations section before anyone can misunderstand the project.
- Treat fixture privacy as part of code quality.

## 🧪 Practice Tasks

1. Draft a README section titled "What this project does not do."
2. Add a test that fails if a report contains a raw account label.
3. Add a CLI usage example with fictional file names.
4. Write three portfolio bullet points focused on engineering habits.
5. Explain why "production-ready fintech platform" would be an unsafe claim.

## ✅ Knowledge Check

1. Why are tests part of portfolio polish?
2. What makes a README useful to a technical reviewer?
3. Why should fixtures be fictional?
4. Why is "no crash" testing too weak for finance code?
5. What should a limitations section protect against?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: evidence, repeatability, protected promises
END

QUESTION 2
BEGIN
  INCLUDE: scope, run steps, tests, examples, limits
END

QUESTION 3
BEGIN
  CONSIDER: privacy, safety, shareability, determinism
END

QUESTION 4
BEGIN
  CONSIDER: business invariants, edge cases, wrong totals
END

QUESTION 5
BEGIN
  CONSIDER: overclaiming, legal/compliance confusion, trust
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 documentation on modules](https://docs.python.org/3.14/tutorial/modules.html)

## 🧭 Takeaways

- Portfolio polish is about reviewability, not decoration.
- Tests should protect money behavior, privacy boundaries, and claims.
- Honest documentation makes a finance capstone more credible.

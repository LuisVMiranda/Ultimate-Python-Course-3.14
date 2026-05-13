# Quality Portfolio Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a quality portfolio proves and what it cannot prove.
- Map tests, reports, and CI checks to professional evidence.
- Describe project confidence without exaggerating.
- Build a small evidence summary for a fictional Python package.

## 🧠 Layman Explanation

A quality portfolio is like a workbench with labeled tools still on it. A reviewer should be able to see what you built, how you checked it, and where the remaining risks are.

It is not enough to say "tested." A professional portfolio shows the shape of the tests, the commands that run them, the risks they cover, and the parts that still need human review.

> Key mental model: portfolio evidence is strongest when another person can repeat it.

## 🌍 Why This Matters

Hiring teams, maintainers, and teammates do not only judge whether code exists. They also judge whether the code is safe to change. A small project with clear tests, honest limitations, and repeatable checks often looks more professional than a larger project with no quality story.

For this realm, evidence means:

- Tests that describe behavior.
- A local command that can be rerun.
- A CI plan that repeats important checks.
- Notes that explain what is covered and what is not covered.
- No real secrets, private paths, or customer data in reports.

## 📚 Concept Walkthrough

| Evidence Type | What It Shows | What It Does Not Prove |
|---|---|---|
| Unit tests | Small rules behave as expected | The whole app is usable |
| Integration tests | Pieces connect correctly | Every edge case is covered |
| Coverage report | Which lines or branches ran | That assertions were meaningful |
| Static checks | Some risky patterns are caught early | The design is correct |
| CI workflow | Checks run in a clean repeatable place | The production system is flawless |
| Review note | Human judgment was applied | The reviewer cannot be wrong |

## 💻 Code Example

This example turns project evidence into a plain-language summary. It does not scan real folders or contact any service.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvidenceItem:
    name: str
    command: str
    covers: str
    limitation: str
    public_safe: bool


def summarize_evidence(items: list[EvidenceItem]) -> str:
    if not items:
        raise ValueError("at least one evidence item is required")

    lines = ["Quality Evidence", "================"]
    for item in items:
        if not item.public_safe:
            raise ValueError(f"{item.name} is not safe for a public portfolio")
        lines.append(f"- {item.name}: run `{item.command}`")
        lines.append(f"  Covers: {item.covers}")
        lines.append(f"  Still limited by: {item.limitation}")
    return "\n".join(lines)


def sample_evidence() -> list[EvidenceItem]:
    return [
        EvidenceItem(
            name="unit tests",
            command="python -m pytest tests",
            covers="pricing rules, invalid quantities, and receipt formatting",
            limitation="does not prove the command-line interface is pleasant",
            public_safe=True,
        ),
        EvidenceItem(
            name="local quality gate",
            command="python tools/quality_gate.py",
            covers="compile checks and test command ordering",
            limitation="does not replace code review",
            public_safe=True,
        ),
    ]


if __name__ == "__main__":
    print(summarize_evidence(sample_evidence()))
```

## ⚠️ Common Mistakes

- Saying "fully tested" when only a few examples were checked.
- Publishing logs that include local usernames, absolute paths, tokens, or private data.
- Treating coverage percentage as the whole quality story.
- Hiding failed experiments instead of explaining the final evidence.
- Letting CI be the first place a command is ever tried.

## 💡 Reminder

Evidence should be repeatable, honest, and safe to show publicly.

## 🧼 Clean-Code Lens

- Use clear names like `covers` and `limitation`.
- Reject unsafe evidence before formatting it.
- Keep formatting separate from data creation.
- Use small data classes to make portfolio claims inspectable.

## 🧪 Practice Tasks

1. Add an `integration tests` evidence item.
2. Add a field named `reviewer_note` and include it in the summary.
3. Change the function so it sorts evidence by name.
4. Add a validation rule that rejects empty commands.
5. Write a short paragraph explaining why coverage is evidence, not proof.

## ✅ Knowledge Check

1. Why is "fully tested" usually a weak portfolio claim?
2. What does CI evidence show that a local screenshot does not?
3. Why should limitations appear beside strengths?
4. What private information should never appear in portfolio logs?
5. Why does the code reject evidence marked as not public-safe?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: overclaim, unknown edge cases, honest confidence
END

CHECK 2
BEGIN
  KEYWORDS: repeatable environment, clean run, shared command
END

CHECK 3
BEGIN
  KEYWORDS: trust, scope, reviewer judgment
END

CHECK 4
BEGIN
  KEYWORDS: usernames, absolute paths, tokens, customer data
END

CHECK 5
BEGIN
  KEYWORDS: public portfolio, privacy, safe evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)
- [Python Packaging User Guide: writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- A quality portfolio is a repeatable evidence trail.
- Evidence is strongest when it includes limitations.
- Public reports must avoid secrets, private paths, and real user data.
- CI supports confidence, but it does not replace design judgment.


# Local Portfolio Plan Builder With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model a realm-focused portfolio plan with Python data structures.
- Validate evidence, gaps, boundaries, and next actions.
- Write a local Markdown plan without publishing it.
- Keep generated career artifacts fictional, reviewable, and safe.

## 🧠 Layman Explanation

A portfolio plan builder is a tidy notebook that writes itself from structured notes. Instead of keeping scattered ideas in your head, you store the direction, evidence, gaps, and next tasks in fields that Python can check.

> Key mental model: a local generator helps you organize thinking; it does not decide what should go public.

## 🌍 Why This Matters

Specialization positioning combines technical evidence and professional judgment. A local plan builder lets you practice that judgment safely. It can remind you to include boundaries, missing skills, and next actions before you rewrite a public README or profile.

| Plan Field | Purpose | Safety Check |
|---|---|---|
| Realm | Names the focus direction | Avoids vague identity claims. |
| Target role signal | Connects to work context | Avoids seniority overclaims. |
| Evidence projects | Shows current proof | Requires visible artifacts. |
| Skill gaps | Names next learning work | Avoids pretending gaps are solved. |
| Claim boundary | Limits public claims | Rejects inflated promises. |

## 📚 Concept Walkthrough

This builder creates a first local plan. The capstone in the next lesson will add stronger validation and tests. Keep this version simple:

1. Define a `PortfolioPlan` dataclass.
2. Validate minimum evidence and boundary fields.
3. Render a Markdown file for local review.
4. Write output to `generated/`.

## 💻 Code Example

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PortfolioPlan:
    learner_focus: str
    target_role_signal: str
    evidence_projects: tuple[str, ...]
    skill_gaps: tuple[str, ...]
    claim_boundary: str
    next_actions: tuple[str, ...]


def validate_plan(plan: PortfolioPlan) -> list[str]:
    issues: list[str] = []
    if len(plan.learner_focus.split()) < 4:
        issues.append("Describe the focus with more context.")
    if len(plan.evidence_projects) < 2:
        issues.append("List at least two evidence projects.")
    if len(plan.skill_gaps) < 2:
        issues.append("List at least two skill gaps.")
    if "not" not in plan.claim_boundary.lower() and "practice" not in plan.claim_boundary.lower():
        issues.append("Add a modest claim boundary.")
    if len(plan.next_actions) < 2:
        issues.append("List at least two next actions.")
    return issues


def render_plan(plan: PortfolioPlan) -> str:
    issues = validate_plan(plan)
    lines = [
        "# Realm-Focused Portfolio Plan",
        "",
        f"Focus: {plan.learner_focus}",
        f"Target role signal: {plan.target_role_signal}",
        f"Claim boundary: {plan.claim_boundary}",
        "",
        "## Evidence Projects",
        *[f"- {project}" for project in plan.evidence_projects],
        "",
        "## Skill Gaps",
        *[f"- {gap}" for gap in plan.skill_gaps],
        "",
        "## Next Actions",
        *[f"- {action}" for action in plan.next_actions],
        "",
        "## Review Issues",
    ]
    if issues:
        lines.extend(f"- {issue}" for issue in issues)
    else:
        lines.append("- No basic issues found; human review still required.")
    return "\n".join(lines)


def write_plan(plan: PortfolioPlan, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "portfolio-plan-draft.md"
    path.write_text(render_plan(plan), encoding="utf-8")
    return path


example_plan = PortfolioPlan(
    learner_focus="Python testing and quality for small command-line utilities.",
    target_role_signal="Junior Python developer interested in reliability and maintainable tools.",
    evidence_projects=(
        "Fictional invoice parser with regression tests.",
        "Local debugging practice set with clear failure notes.",
    ),
    skill_gaps=("More pytest fixture practice.", "More documentation for edge cases."),
    claim_boundary="This is practice evidence, not proof of job readiness or production approval.",
    next_actions=("Add one test-focused README section.", "Review profile wording for overclaims."),
)

print(write_plan(example_plan, Path("generated/month11-portfolio-plan-builder")))
```

## ⚠️ Common Mistakes

- Writing the generated draft directly into a public profile.
- Using real employer, customer, or private repository facts.
- Leaving skill gaps out because they feel uncomfortable.
- Claiming that a plan proves job readiness.
- Letting validation rules become too clever for a beginner to explain.

## 💡 Reminder

Generated career text should stop at a local draft until you review privacy, evidence, and tone.

## 🧼 Clean-Code Lens

- Model related fields together with a dataclass.
- Keep validation and rendering separate.
- Write files with explicit UTF-8 encoding.
- Use `Path` instead of string-building file paths.
- Keep output in a local generated folder.

## 🧪 Practice Tasks

1. Change the example focus to a different Python realm.
2. Add a third evidence project with a clear proof artifact.
3. Add validation for an empty target role signal.
4. Add a section named `What I Will Not Claim Yet`.
5. Explain why a local draft is safer than direct publishing.

## ✅ Knowledge Check

1. What does the plan builder generate?
2. Why should validation and rendering be separate?
3. Why does the plan include skill gaps?
4. What does the claim boundary prevent?
5. Why should generated profile material require human review?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: local Markdown draft, generated folder
END

QUESTION 2
BEGIN
  CONSIDER: testability, simpler changes, separate responsibilities
END

QUESTION 3
BEGIN
  CONSIDER: roadmap, honest next work, no pretending
END

QUESTION 4
BEGIN
  WATCH: hiring proof, production approval, seniority overclaim
END

QUESTION 5
BEGIN
  WATCH: privacy, context, tone, public visibility
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: About your profile](https://docs.github.com/en/account-and-profile/concepts/personal-profile)

## 🧭 Takeaways

- A local plan builder turns specialization notes into reviewable artifacts.
- Validation catches missing evidence, gaps, and boundaries.
- Generated career material should remain private until reviewed.
- The next capstone will make the builder more complete and testable.

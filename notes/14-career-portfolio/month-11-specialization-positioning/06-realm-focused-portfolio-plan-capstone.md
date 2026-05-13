# Realm-Focused Portfolio Plan Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local realm-focused portfolio plan generator.
- Validate specialization plans for evidence, gaps, privacy, and honest claims.
- Generate Markdown and JSON review artifacts with Python.
- Run deterministic tests for clean, weak, unsafe, and inflated plans.

## 🧠 Layman Explanation

This capstone is a career-positioning rehearsal room. You describe a fictional specialization direction, the program checks whether the plan is specific and safe, and it writes local artifacts you can review before changing a public profile.

> Key mental model: a portfolio plan organizes your next move; it does not certify your career readiness.

## 🌍 Why This Matters

Specialization becomes useful when it is attached to evidence and limits. A learner can say, "I am focusing on Python testing and quality," then show projects, tests, documentation, gaps, and next actions. This is more trustworthy than claiming expertise without proof.

| Capstone Part | Professional Habit | Safety Boundary |
|---|---|---|
| Structured plan | Connects focus to evidence | Uses fictional or sanitized examples. |
| Validation | Finds gaps before sharing | Rejects secrets and private facts. |
| Markdown output | Supports human review | Writes local files only. |
| JSON report | Supports repeatable checks | Avoids hiring and production promises. |
| Tests | Protects behavior | Does not certify the profile. |

## 📚 Concept Walkthrough

The generator will:

1. Define portfolio plans and evidence projects as dataclasses.
2. Validate focus, role signal, evidence, gaps, boundaries, and next actions.
3. Reject private markers, unsafe publishing language, and inflated claims.
4. Render a Markdown plan for local review.
5. Render a JSON report for repeatable status checks.
6. Run `unittest` checks when called with `--test`.

## 🧩 Complete Capstone

```python
import argparse
import json
import unittest
from dataclasses import dataclass, replace
from pathlib import Path


PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "private repo", "internal host")
UNSAFE_ACTIONS = ("publish automatically", "scrape recruiters", "message employers", "apply automatically")
INFLATED_CLAIMS = ("expert", "senior-level", "guarantees hiring", "production-ready", "fully secure", "certified")


@dataclass(frozen=True)
class EvidenceProject:
    title: str
    problem: str
    proof: str
    boundary: str


@dataclass(frozen=True)
class PortfolioPlan:
    learner_focus: str
    target_role_signal: str
    realm: str
    evidence_projects: tuple[EvidenceProject, ...]
    skill_gaps: tuple[str, ...]
    profile_message: str
    claim_boundary: str
    next_actions: tuple[str, ...]


def find_blocked_terms(text: str, blocked_terms: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in blocked_terms if term in lowered]


def combined_plan_text(plan: PortfolioPlan) -> str:
    project_text = " ".join(
        " ".join((project.title, project.problem, project.proof, project.boundary))
        for project in plan.evidence_projects
    )
    return " ".join(
        [
            plan.learner_focus,
            plan.target_role_signal,
            plan.realm,
            project_text,
            " ".join(plan.skill_gaps),
            plan.profile_message,
            plan.claim_boundary,
            " ".join(plan.next_actions),
        ]
    )


def validate_project(project: EvidenceProject) -> list[str]:
    issues: list[str] = []
    if len(project.title.split()) < 3:
        issues.append(f"Project '{project.title}' needs a clearer title.")
    if len(project.problem.split()) < 6:
        issues.append(f"Project '{project.title}' needs a stronger problem statement.")
    if len(project.proof.split()) < 5:
        issues.append(f"Project '{project.title}' needs a visible proof artifact.")
    if "not" not in project.boundary.lower() and "fictional" not in project.boundary.lower():
        issues.append(f"Project '{project.title}' needs a boundary.")
    return issues


def validate_plan(plan: PortfolioPlan) -> list[str]:
    issues: list[str] = []
    required_fields = {
        "learner_focus": plan.learner_focus,
        "target_role_signal": plan.target_role_signal,
        "realm": plan.realm,
        "profile_message": plan.profile_message,
        "claim_boundary": plan.claim_boundary,
    }
    for field_name, value in required_fields.items():
        if not value.strip():
            issues.append(f"Missing {field_name}.")

    if len(plan.learner_focus.split()) < 6:
        issues.append("Explain the learner focus with more context.")
    if len(plan.evidence_projects) < 2:
        issues.append("List at least two evidence projects.")
    if len(plan.skill_gaps) < 2:
        issues.append("List at least two skill gaps.")
    if len(plan.next_actions) < 2:
        issues.append("List at least two next actions.")
    if "practice" not in plan.claim_boundary.lower() and "not" not in plan.claim_boundary.lower():
        issues.append("Claim boundary must be modest and explicit.")
    if "learning" not in plan.profile_message.lower() and "building" not in plan.profile_message.lower():
        issues.append("Profile message should describe current learning or building.")

    for project in plan.evidence_projects:
        issues.extend(validate_project(project))

    combined = combined_plan_text(plan)
    if "fictional" not in combined.lower() and "sanitized" not in combined.lower():
        issues.append("Plan must say examples are fictional or sanitized.")
    if find_blocked_terms(combined, PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if find_blocked_terms(combined, UNSAFE_ACTIONS):
        issues.append("Remove unsafe account or outreach automation.")
    if find_blocked_terms(combined, INFLATED_CLAIMS):
        issues.append("Remove inflated career, seniority, security, or production claims.")
    return issues


def plan_status(plan: PortfolioPlan) -> dict[str, object]:
    issues = validate_plan(plan)
    return {
        "realm": plan.realm,
        "status": "ready_for_human_review" if not issues else "needs_revision",
        "issue_count": len(issues),
        "issues": issues,
    }


def render_markdown(plans: list[PortfolioPlan]) -> str:
    lines = [
        "# Realm-Focused Portfolio Plans",
        "",
        "These fictional or sanitized plans support local review before any public profile update.",
        "",
    ]
    for plan in plans:
        status = plan_status(plan)
        lines.extend(
            [
                f"## {plan.realm}",
                f"- Status: {status['status']}",
                f"- Focus: {plan.learner_focus}",
                f"- Target role signal: {plan.target_role_signal}",
                f"- Profile message: {plan.profile_message}",
                f"- Claim boundary: {plan.claim_boundary}",
                "",
                "### Evidence Projects",
            ]
        )
        for project in plan.evidence_projects:
            lines.extend(
                [
                    f"- {project.title}",
                    f"  - Problem: {project.problem}",
                    f"  - Proof: {project.proof}",
                    f"  - Boundary: {project.boundary}",
                ]
            )
        lines.append("")
        lines.append("### Skill Gaps")
        lines.extend(f"- {gap}" for gap in plan.skill_gaps)
        lines.append("")
        lines.append("### Next Actions")
        lines.extend(f"- {action}" for action in plan.next_actions)
        if status["issues"]:
            lines.append("")
            lines.append("### Review Issues")
            lines.extend(f"- {issue}" for issue in status["issues"])
        lines.append("")
    return "\n".join(lines)


def default_plans() -> list[PortfolioPlan]:
    return [
        PortfolioPlan(
            learner_focus="Python testing and quality for small command-line and file-processing utilities.",
            target_role_signal="Junior Python developer interested in maintainable tools and clear regression tests.",
            realm="Testing and Quality",
            evidence_projects=(
                EvidenceProject(
                    title="Fictional invoice parser tests",
                    problem="A local parser needs confidence before future refactoring work.",
                    proof="README summary plus deterministic unittest cases for valid and invalid rows.",
                    boundary="This is fictional practice and not proof of accounting compliance.",
                ),
                EvidenceProject(
                    title="Sanitized debugging practice set",
                    problem="Learners need repeatable bugs for explaining traceback and regression thinking.",
                    proof="Generated local prompts, expected symptoms, and review checklist.",
                    boundary="This sanitized set is not an interview guarantee.",
                ),
            ),
            skill_gaps=("More pytest fixture practice.", "More documentation around edge-case decisions."),
            profile_message=(
                "I am learning Python testing and quality by building local, fictional utilities with readable tests, "
                "debugging notes, and honest limitations."
            ),
            claim_boundary="This plan is practice evidence, not proof of hiring readiness, security approval, or production readiness.",
            next_actions=("Add one focused README evidence section.", "Review public wording for privacy and overclaims."),
        )
    ]


def write_outputs(plans: list[PortfolioPlan], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown_path = output_dir / "portfolio-plan.md"
    report_path = output_dir / "portfolio-plan-review.json"
    markdown_path.write_text(render_markdown(plans), encoding="utf-8")
    report = {
        "plans": [plan_status(plan) for plan in plans],
        "source": "fictional local specialization positioning practice",
        "claim_boundary": "planning support only, not hiring, security, or production proof",
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return markdown_path, report_path


class PortfolioPlanTests(unittest.TestCase):
    def test_clean_plan_is_ready_for_human_review(self) -> None:
        plan = default_plans()[0]
        self.assertEqual(validate_plan(plan), [])

    def test_plan_requires_two_evidence_projects(self) -> None:
        plan = default_plans()[0]
        weak = replace(plan, evidence_projects=plan.evidence_projects[:1])
        self.assertIn("List at least two evidence projects.", validate_plan(weak))

    def test_private_marker_is_rejected(self) -> None:
        plan = default_plans()[0]
        unsafe = replace(plan, profile_message="Learning from a private repo token.")
        self.assertIn("Remove private or credential-like details.", validate_plan(unsafe))

    def test_unsafe_action_is_rejected(self) -> None:
        plan = default_plans()[0]
        unsafe = replace(plan, next_actions=("Publish automatically to profile.", "Review later."))
        self.assertIn("Remove unsafe account or outreach automation.", validate_plan(unsafe))

    def test_inflated_claim_is_rejected(self) -> None:
        plan = default_plans()[0]
        inflated = replace(plan, profile_message="I am a senior-level expert and guaranteed hiring.")
        self.assertIn("Remove inflated career, seniority, security, or production claims.", validate_plan(inflated))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate local realm-focused portfolio plans.")
    parser.add_argument("--test", action="store_true", help="Run deterministic tests instead of writing files.")
    parser.add_argument(
        "--output-dir",
        default="generated/month11-career-specialization-plan",
        help="Local folder for generated portfolio plan artifacts.",
    )
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["portfolio-plan-tests"], exit=False)
        return

    markdown_path, report_path = write_outputs(default_plans(), Path(args.output_dir))
    print(f"Wrote {markdown_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating a realm-focused plan as proof that a learner is job-ready.
- Including tokens, private repository names, real customer details, or internal hosts.
- Listing only one project and calling it a specialization.
- Claiming seniority, security approval, or production readiness without evidence.
- Automating public profile updates from generated text.

## 💡 Reminder

The capstone is strongest when it helps you choose honest next actions, not when it tries to sound impressive.

## 🧼 Clean-Code Lens

- Keep validation, rendering, output writing, and tests in separate functions.
- Use deterministic default data so tests remain predictable.
- Write generated artifacts to a local `generated/` folder.
- Check blocked terms across all learner-visible fields.
- Use `unittest` for repeatable behavior checks.

## 🧪 Practice Tasks

1. Add a second plan for a different Python realm.
2. Add validation that each evidence project proof mentions an artifact.
3. Add a Markdown section named `What I Will Not Claim Yet`.
4. Run the capstone with `--test` and explain one assertion.
5. Write a one-sentence public profile update based only on the clean plan.

## ✅ Knowledge Check

1. What files does the capstone generate in normal mode?
2. Why does the validator require at least two evidence projects?
3. Why does the capstone reject automatic publishing language?
4. What does `--test` change about the program behavior?
5. Why is "planning support only" a better claim than "job-ready proof"?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: Markdown plan, JSON report, local generated folder
END

QUESTION 2
BEGIN
  CONSIDER: pattern of evidence, not one isolated example
END

QUESTION 3
BEGIN
  WATCH: public account safety, privacy, human review
END

QUESTION 4
BEGIN
  CONSIDER: runs unittest, avoids normal artifact-writing goal, deterministic checks
END

QUESTION 5
BEGIN
  WATCH: overclaiming, scope, trust, evidence limits
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [GitHub Docs: About your profile](https://docs.github.com/en/account-and-profile/concepts/personal-profile)

## 🧭 Takeaways

- A specialization plan should connect realm, role signal, evidence, gaps, boundaries, and next actions.
- Validation keeps public career artifacts safer and more honest.
- Local generated plans support review; they do not certify job readiness.
- Tests protect the generator's behavior and make future edits safer.

# Job-Ready Portfolio Package Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local portfolio package generator.
- Validate projects, application briefs, privacy boundaries, and claim limits.
- Generate Markdown and JSON review artifacts with Python.
- Run deterministic tests for clean, weak, unsafe, inflated, and incomplete packages.

## 🧠 Layman Explanation

This capstone is the final packing table for your course evidence. You place fictional or sanitized project facts on the table, the program checks whether the package is specific and safe, and it writes local files for human review.

> Key mental model: a job-ready portfolio package is organized for review; it is not a hiring guarantee.

## 🌍 Why This Matters

A final course portfolio should show more than code. It should show project purpose, proof artifacts, tests, documentation, privacy awareness, honest claims, and next steps. This capstone turns those habits into a repeatable local workflow.

| Capstone Part | Professional Habit | Safety Boundary |
|---|---|---|
| Structured projects | Shows selected evidence | Uses fictional or sanitized facts |
| Validation | Finds weak or risky claims | Rejects secrets and private markers |
| Markdown package | Supports reviewer reading | Stays local until reviewed |
| Application brief | Connects evidence to a role | Avoids automatic applications |
| JSON report | Makes status repeatable | Does not certify hiring readiness |
| Tests | Protects behavior | Does not replace human judgment |

## 📚 Concept Walkthrough

The generator will:

1. Define projects, application briefs, and portfolio packages as dataclasses.
2. Validate project summaries, evidence, tests, documentation, privacy boundaries, and next actions.
3. Reject private markers, unsafe account actions, and inflated claims.
4. Render a Markdown portfolio package.
5. Render a Markdown application brief.
6. Render a JSON review report.
7. Run `unittest` checks when called with `--test`.

## 🧩 Complete Capstone

```python
import argparse
import json
import unittest
from dataclasses import dataclass, replace
from pathlib import Path


PRIVATE_MARKERS = ("password", "secret", "token", "real customer", "private repo", "internal host")
UNSAFE_ACTIONS = ("apply automatically", "message recruiters", "publish automatically", "scrape jobs")
INFLATED_CLAIMS = ("guaranteed hiring", "senior-level", "expert", "fully secure", "production-ready", "certified")


@dataclass(frozen=True)
class PortfolioProject:
    title: str
    problem: str
    evidence: tuple[str, ...]
    tests_or_checks: tuple[str, ...]
    documentation: tuple[str, ...]
    limitation: str
    next_action: str


@dataclass(frozen=True)
class ApplicationBrief:
    role_focus: str
    strongest_project: str
    technical_habits: tuple[str, ...]
    boundary: str
    next_growth_step: str


@dataclass(frozen=True)
class PortfolioPackage:
    learner_summary: str
    projects: tuple[PortfolioProject, ...]
    application_brief: ApplicationBrief
    public_claim_boundary: str


def find_blocked_terms(text: str, blocked_terms: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [term for term in blocked_terms if term in lowered]


def combined_project_text(project: PortfolioProject) -> str:
    return " ".join(
        [
            project.title,
            project.problem,
            " ".join(project.evidence),
            " ".join(project.tests_or_checks),
            " ".join(project.documentation),
            project.limitation,
            project.next_action,
        ]
    )


def combined_package_text(package: PortfolioPackage) -> str:
    project_text = " ".join(combined_project_text(project) for project in package.projects)
    brief = package.application_brief
    return " ".join(
        [
            package.learner_summary,
            project_text,
            brief.role_focus,
            brief.strongest_project,
            " ".join(brief.technical_habits),
            brief.boundary,
            brief.next_growth_step,
            package.public_claim_boundary,
        ]
    )


def validate_project(project: PortfolioProject) -> list[str]:
    issues: list[str] = []
    if len(project.title.split()) < 3:
        issues.append(f"{project.title}: use a clearer project title.")
    if len(project.problem.split()) < 8:
        issues.append(f"{project.title}: explain the problem with more context.")
    if len(project.evidence) < 3:
        issues.append(f"{project.title}: list at least three evidence artifacts.")
    if not project.tests_or_checks:
        issues.append(f"{project.title}: list at least one test or check.")
    if len(project.documentation) < 2:
        issues.append(f"{project.title}: list at least two documentation artifacts.")
    if "not" not in project.limitation.lower() and "practice" not in project.limitation.lower():
        issues.append(f"{project.title}: limitation must be modest and explicit.")
    if len(project.next_action.split()) < 4:
        issues.append(f"{project.title}: next action needs more detail.")
    return issues


def validate_application_brief(brief: ApplicationBrief, project_titles: tuple[str, ...]) -> list[str]:
    issues: list[str] = []
    if len(brief.role_focus.split()) < 4:
        issues.append("Application brief needs a clearer role focus.")
    if brief.strongest_project not in project_titles:
        issues.append("Application brief must reference one selected project title.")
    if len(brief.technical_habits) < 3:
        issues.append("Application brief should name at least three technical habits.")
    if "not" not in brief.boundary.lower() and "practice" not in brief.boundary.lower():
        issues.append("Application brief boundary must be modest and explicit.")
    if len(brief.next_growth_step.split()) < 4:
        issues.append("Application brief needs a concrete next growth step.")
    return issues


def validate_package(package: PortfolioPackage) -> list[str]:
    issues: list[str] = []
    if len(package.learner_summary.split()) < 10:
        issues.append("Learner summary needs more context.")
    if len(package.projects) < 3:
        issues.append("Select at least three projects for the final package.")
    if "not" not in package.public_claim_boundary.lower():
        issues.append("Public claim boundary must say what the package does not prove.")

    project_titles = tuple(project.title for project in package.projects)
    for project in package.projects:
        issues.extend(validate_project(project))
    issues.extend(validate_application_brief(package.application_brief, project_titles))

    combined = combined_package_text(package)
    lowered = combined.lower()
    if "fictional" not in lowered and "sanitized" not in lowered:
        issues.append("Package must say examples are fictional or sanitized.")
    if find_blocked_terms(combined, PRIVATE_MARKERS):
        issues.append("Remove private or credential-like details.")
    if find_blocked_terms(combined, UNSAFE_ACTIONS):
        issues.append("Remove unsafe account, outreach, publishing, or job-scraping automation.")
    if find_blocked_terms(combined, INFLATED_CLAIMS):
        issues.append("Remove inflated career, seniority, security, production, or certification claims.")
    return issues


def package_status(package: PortfolioPackage) -> dict[str, object]:
    issues = validate_package(package)
    return {
        "status": "ready_for_human_review" if not issues else "needs_revision",
        "project_count": len(package.projects),
        "issue_count": len(issues),
        "issues": issues,
    }


def render_portfolio_package(package: PortfolioPackage) -> str:
    status = package_status(package)
    lines = [
        "# Job-Ready Portfolio Package",
        "",
        "This local package uses fictional or sanitized facts for human review before public sharing.",
        "",
        f"- Status: {status['status']}",
        f"- Learner summary: {package.learner_summary}",
        f"- Public claim boundary: {package.public_claim_boundary}",
        "",
        "## Selected Projects",
    ]
    for project in package.projects:
        lines.extend(
            [
                f"### {project.title}",
                f"- Problem: {project.problem}",
                f"- Limitation: {project.limitation}",
                f"- Next action: {project.next_action}",
                "",
                "Evidence:",
            ]
        )
        lines.extend(f"- {item}" for item in project.evidence)
        lines.append("")
        lines.append("Tests or checks:")
        lines.extend(f"- {item}" for item in project.tests_or_checks)
        lines.append("")
        lines.append("Documentation:")
        lines.extend(f"- {item}" for item in project.documentation)
        lines.append("")
    if status["issues"]:
        lines.append("## Review Issues")
        lines.extend(f"- {issue}" for issue in status["issues"])
        lines.append("")
    return "\n".join(lines)


def render_application_brief(package: PortfolioPackage) -> str:
    brief = package.application_brief
    habits = ", ".join(brief.technical_habits)
    return "\n".join(
        [
            "# Application Brief",
            "",
            "Review and tailor this local draft before using it in any application.",
            "",
            f"- Role focus: {brief.role_focus}",
            f"- Strongest project: {brief.strongest_project}",
            f"- Technical habits: {habits}",
            f"- Boundary: {brief.boundary}",
            f"- Next growth step: {brief.next_growth_step}",
            "",
            (
                f"I am building toward {brief.role_focus}. My strongest matching evidence is "
                f"{brief.strongest_project}, which demonstrates {habits}. {brief.boundary} "
                f"My next growth step is {brief.next_growth_step}"
            ),
        ]
    )


def default_package() -> PortfolioPackage:
    return PortfolioPackage(
        learner_summary=(
            "Python learner preparing a fictional and sanitized portfolio package focused on clear evidence, "
            "local tools, tests, documentation, and honest limitations."
        ),
        projects=(
            PortfolioProject(
                title="Fictional CSV Reconciliation Tool",
                problem="Compares local practice CSV files and reports mismatches for correctness-focused automation.",
                evidence=("README with setup", "unit tests", "sample mismatch report"),
                tests_or_checks=("unittest cases for matching, missing, and malformed rows",),
                documentation=("usage example", "limitations section"),
                limitation="Not connected to real financial accounts, customer data, or production systems.",
                next_action="Add clearer notes for duplicate row edge cases.",
            ),
            PortfolioProject(
                title="Sanitized Debugging Practice Set",
                problem="Organizes repeatable debugging prompts so learners can explain symptoms and regression tests.",
                evidence=("prompt catalog", "expected symptom notes", "review checklist"),
                tests_or_checks=("deterministic validation for required prompt fields",),
                documentation=("README overview", "answer-key pointer format"),
                limitation="Practice support only, not an interview guarantee or certification.",
                next_action="Add more examples covering file parsing mistakes.",
            ),
            PortfolioProject(
                title="Fictional Architecture Notes Generator",
                problem="Creates local architecture notes that explain components, data flow, tradeoffs, and limits.",
                evidence=("generated Markdown", "JSON review report", "capstone tests"),
                tests_or_checks=("unittest checks for weak, unsafe, and inflated notes",),
                documentation=("local output description", "privacy boundary section"),
                limitation="Not proof of production readiness, scalability, or security approval.",
                next_action="Add one more sanitized project scenario for comparison.",
            ),
        ),
        application_brief=ApplicationBrief(
            role_focus="junior Python developer roles involving local tools and quality habits",
            strongest_project="Fictional CSV Reconciliation Tool",
            technical_habits=("input validation", "unit testing", "clear documentation"),
            boundary="This is learning evidence with fictional data, not proof of production experience.",
            next_growth_step="Improve edge-case documentation and add one integration-style check.",
        ),
        public_claim_boundary=(
            "This package is organized for human review and targeted applications; it is not a hiring guarantee, "
            "security approval, production approval, or seniority claim."
        ),
    )


def write_outputs(package: PortfolioPackage, output_dir: Path) -> tuple[Path, Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    package_path = output_dir / "portfolio-package.md"
    brief_path = output_dir / "application-brief.md"
    report_path = output_dir / "portfolio-review-report.json"
    package_path.write_text(render_portfolio_package(package), encoding="utf-8")
    brief_path.write_text(render_application_brief(package), encoding="utf-8")
    report = {
        "status": package_status(package),
        "source": "fictional local career capstone practice",
        "claim_boundary": "human review support only, not hiring, security, production, or certification proof",
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return package_path, brief_path, report_path


class PortfolioPackageTests(unittest.TestCase):
    def test_clean_package_is_ready_for_human_review(self) -> None:
        package = default_package()
        self.assertEqual(validate_package(package), [])

    def test_package_requires_three_projects(self) -> None:
        package = default_package()
        weak = replace(package, projects=package.projects[:2])
        self.assertIn("Select at least three projects for the final package.", validate_package(weak))

    def test_private_marker_is_rejected(self) -> None:
        package = default_package()
        unsafe = replace(package, learner_summary="Learning from a private repo token.")
        self.assertIn("Remove private or credential-like details.", validate_package(unsafe))

    def test_unsafe_action_is_rejected(self) -> None:
        package = default_package()
        brief = replace(package.application_brief, next_growth_step="Apply automatically after generating this package.")
        unsafe = replace(package, application_brief=brief)
        self.assertIn(
            "Remove unsafe account, outreach, publishing, or job-scraping automation.",
            validate_package(unsafe),
        )

    def test_inflated_claim_is_rejected(self) -> None:
        package = default_package()
        inflated = replace(package, public_claim_boundary="This certified package guarantees hiring.")
        self.assertIn(
            "Remove inflated career, seniority, security, production, or certification claims.",
            validate_package(inflated),
        )

    def test_application_brief_must_reference_selected_project(self) -> None:
        package = default_package()
        brief = replace(package.application_brief, strongest_project="Missing Project")
        invalid = replace(package, application_brief=brief)
        self.assertIn("Application brief must reference one selected project title.", validate_package(invalid))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a local job-ready portfolio package for human review.")
    parser.add_argument("--test", action="store_true", help="Run deterministic tests instead of writing files.")
    parser.add_argument(
        "--output-dir",
        default="generated/month12-career-portfolio-package",
        help="Local folder for generated portfolio package artifacts.",
    )
    args = parser.parse_args()

    if args.test:
        unittest.main(argv=["portfolio-package-tests"], exit=False)
        return

    package_path, brief_path, report_path = write_outputs(default_package(), Path(args.output_dir))
    print(f"Wrote {package_path}")
    print(f"Wrote {brief_path}")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Treating the generated package as proof of employability.
- Including secrets, private repositories, real customer details, or internal hosts.
- Letting one project carry the whole portfolio.
- Claiming seniority, security approval, certification, or production readiness.
- Automating applications, recruiter messages, job scraping, or public publishing.

## 💡 Reminder

The capstone is successful when it makes review easier and safer, not when it makes the learner sound bigger than the evidence.

## 🧼 Clean-Code Lens

- Keep dataclasses focused on data, not side effects.
- Keep validation, rendering, status reporting, output writing, and tests separate.
- Use deterministic default data so tests are stable.
- Keep generated files under a local `generated/` folder.
- Use exact issue messages so tests can catch behavior changes.

## 🧪 Practice Tasks

1. Add a fourth selected project from another course realm.
2. Add validation that every evidence item names a concrete artifact.
3. Add a `portfolio-index.md` output that lists files a reviewer should open first.
4. Run the capstone with `--test` and explain one failing scenario.
5. Rewrite the application brief for a different role focus without changing the project evidence.

## ✅ Knowledge Check

1. What three files does the capstone generate in normal mode?
2. Why does the package require at least three selected projects?
3. Why must the application brief reference one selected project title?
4. What does `--test` change about the program behavior?
5. Why is "organized for human review" safer than "guaranteed hiring"?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: portfolio package, application brief, JSON review report
END

QUESTION 2
BEGIN
  CONSIDER: pattern of evidence, not one isolated artifact
END

QUESTION 3
BEGIN
  WATCH: role story must connect to real selected evidence
END

QUESTION 4
BEGIN
  CONSIDER: runs unittest, avoids normal artifact-writing goal, deterministic checks
END

QUESTION 5
BEGIN
  WATCH: overclaiming, hiring uncertainty, trust, evidence limits
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- The final portfolio package should organize evidence, not inflate claims.
- Privacy and claim review are part of professional career preparation.
- Local generated artifacts support careful review before public sharing.
- Deterministic tests protect the package generator from quiet regressions.

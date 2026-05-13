# 06 - Small Useful Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local scope planner for a small portfolio utility.
- Generate a Markdown scope brief and JSON validation report.
- Block missing scope fields, unsafe markers, and oversized first versions.
- Run deterministic `unittest` checks for clean and risky plans.
- Explain why this capstone prepares a project for review, not publication.

## 🧠 Layman Explanation

This capstone is a planning assistant. You give Python the facts for a fictional utility idea, and it creates a scope brief plus a review report.

The script does not build the final utility. It helps you decide whether the utility is small, safe, and clear enough to build next.

> Mental model: this capstone turns an idea into a reviewable build plan.

## 🌍 Why This Matters

Many beginners start projects by coding first and planning later. This capstone reverses that habit. It creates visible planning evidence before implementation begins.

This capstone applies the Career and Portfolio Agent, Cybersecurity Agent, Testing and Quality Agent, and Proofreading and Learning Experience Agent together. It uses fictional local data, avoids credentials and private personal data, includes deterministic tests, and keeps all generated output local.

## 📚 Concept Walkthrough

| Capstone Part | Evidence Produced | Review Purpose |
|---|---|---|
| Scope dataclass | Structured project facts | Keep project promise consistent |
| Markdown brief | `scope-brief.md` | Give a reviewer a readable plan |
| Validation report | `scope-review.json` | Show blockers and warnings |
| Blocked terms | Safety checks | Catch secrets and inflated claims |
| Unit tests | `--test` mode | Prove clean, missing, unsafe, and oversized plans behave predictably |

## 💻 Code Example

Run this script from a practice folder. It writes controlled output under `generated/month03-career-scope-capstone/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import unittest


BLOCKED_TERMS = ("password", "secret", "token", ".env", "home address", "production ready", "guaranteed")
MAX_FEATURES = 4


@dataclass(frozen=True)
class UtilityScope:
    name: str
    audience: str
    workflow: str
    features: tuple[str, ...]
    outputs: tuple[str, ...]
    limits: tuple[str, ...]
    milestones: tuple[str, ...]
    acceptance_checks: tuple[str, ...]
    privacy_notes: tuple[str, ...]


@dataclass(frozen=True)
class ScopeReview:
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def ready_for_human_review(self) -> bool:
        return not self.blockers


def demo_scope() -> UtilityScope:
    return UtilityScope(
        name="Practice Summary Helper",
        audience="beginner Python learners",
        workflow="turn local fictional practice entries into a weekly Markdown summary",
        features=(
            "Validate required entry fields.",
            "Calculate total practice minutes.",
            "Write a Markdown summary.",
        ),
        outputs=("scope brief", "Markdown weekly summary", "JSON review report"),
        limits=("Fictional data only", "No accounts", "No cloud sync"),
        milestones=(
            "Validate local entries",
            "Format weekly summary",
            "Write local generated files",
        ),
        acceptance_checks=(
            "Reject entries without a topic.",
            "Reject negative practice minutes.",
            "Summary includes total minutes and next action.",
        ),
        privacy_notes=(
            "Do not include credentials.",
            "Do not include real personal data.",
            "Review screenshots before public sharing.",
        ),
    )


def joined_text(scope: UtilityScope) -> str:
    values: list[str] = [
        scope.name,
        scope.audience,
        scope.workflow,
        *scope.features,
        *scope.outputs,
        *scope.limits,
        *scope.milestones,
        *scope.acceptance_checks,
        *scope.privacy_notes,
    ]
    return " ".join(values).lower()


def validate_scope(scope: UtilityScope) -> ScopeReview:
    blockers: list[str] = []
    warnings: list[str] = []
    required_text = {
        "name": scope.name,
        "audience": scope.audience,
        "workflow": scope.workflow,
    }
    for field, value in required_text.items():
        if not value.strip():
            blockers.append(f"Missing required field: {field}")
    required_lists = {
        "features": scope.features,
        "outputs": scope.outputs,
        "limits": scope.limits,
        "milestones": scope.milestones,
        "acceptance_checks": scope.acceptance_checks,
        "privacy_notes": scope.privacy_notes,
    }
    for field, values in required_lists.items():
        if not values:
            blockers.append(f"Missing required list: {field}")
    if len(scope.features) > MAX_FEATURES:
        blockers.append("Too many first-version features.")
    text = joined_text(scope)
    for term in BLOCKED_TERMS:
        if term in text:
            blockers.append(f"Blocked term found: {term}")
    if "fictional" not in text:
        warnings.append("State that practice data is fictional.")
    if len(scope.milestones) > 5:
        warnings.append("Milestone list may be too large for a first version.")
    return ScopeReview(blockers=tuple(blockers), warnings=tuple(warnings))


def bullet_list(items: tuple[str, ...]) -> str:
    return "".join(f"- {item}\n" for item in items)


def format_scope_brief(scope: UtilityScope, review: ScopeReview) -> str:
    blocker_text = bullet_list(review.blockers) if review.blockers else "- No blockers found.\n"
    warning_text = bullet_list(review.warnings) if review.warnings else "- No warnings found.\n"
    return (
        f"# {scope.name} Scope Brief\n\n"
        "## Audience\n\n"
        f"{scope.audience}\n\n"
        "## Workflow\n\n"
        f"{scope.workflow}\n\n"
        "## First-Version Features\n\n"
        f"{bullet_list(scope.features)}\n"
        "## Outputs\n\n"
        f"{bullet_list(scope.outputs)}\n"
        "## Limits\n\n"
        f"{bullet_list(scope.limits)}\n"
        "## Milestones\n\n"
        f"{bullet_list(scope.milestones)}\n"
        "## Acceptance Checks\n\n"
        f"{bullet_list(scope.acceptance_checks)}\n"
        "## Privacy Notes\n\n"
        f"{bullet_list(scope.privacy_notes)}\n"
        "## Review Blockers\n\n"
        f"{blocker_text}\n"
        "## Review Warnings\n\n"
        f"{warning_text}"
    )


def write_outputs(output_dir: Path, scope: UtilityScope, review: ScopeReview) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown = format_scope_brief(scope, review)
    (output_dir / "scope-brief.md").write_text(markdown, encoding="utf-8")
    report = {
        "ready_for_human_review": review.ready_for_human_review,
        "blockers": list(review.blockers),
        "warnings": list(review.warnings),
        "published": False,
    }
    (output_dir / "scope-review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


class ScopePlannerTests(unittest.TestCase):
    def test_demo_scope_is_ready_for_human_review(self) -> None:
        review = validate_scope(demo_scope())
        self.assertTrue(review.ready_for_human_review)

    def test_missing_audience_blocks_review(self) -> None:
        scope = demo_scope()
        broken = UtilityScope(
            name=scope.name,
            audience="",
            workflow=scope.workflow,
            features=scope.features,
            outputs=scope.outputs,
            limits=scope.limits,
            milestones=scope.milestones,
            acceptance_checks=scope.acceptance_checks,
            privacy_notes=scope.privacy_notes,
        )
        review = validate_scope(broken)
        self.assertIn("Missing required field: audience", review.blockers)

    def test_blocked_term_blocks_review(self) -> None:
        scope = demo_scope()
        risky = UtilityScope(
            name=scope.name,
            audience=scope.audience,
            workflow=scope.workflow,
            features=scope.features + ("Read a token from local notes.",),
            outputs=scope.outputs,
            limits=scope.limits,
            milestones=scope.milestones,
            acceptance_checks=scope.acceptance_checks,
            privacy_notes=scope.privacy_notes,
        )
        review = validate_scope(risky)
        self.assertIn("Blocked term found: token", review.blockers)

    def test_too_many_features_blocks_review(self) -> None:
        scope = demo_scope()
        oversized = UtilityScope(
            name=scope.name,
            audience=scope.audience,
            workflow=scope.workflow,
            features=("one", "two", "three", "four", "five"),
            outputs=scope.outputs,
            limits=scope.limits,
            milestones=scope.milestones,
            acceptance_checks=scope.acceptance_checks,
            privacy_notes=scope.privacy_notes,
        )
        review = validate_scope(oversized)
        self.assertIn("Too many first-version features.", review.blockers)

    def test_report_keeps_publication_boundary(self) -> None:
        review = validate_scope(demo_scope())
        self.assertFalse(bool(review.blockers))
        self.assertTrue(review.ready_for_human_review)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local scope pack for a small utility.")
    parser.add_argument("--output", default="generated/month03-career-scope-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ScopePlannerTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    scope = demo_scope()
    review = validate_scope(scope)
    write_outputs(Path(args.output), scope, review)
    print(f"Scope ready for human review: {review.ready_for_human_review}")
    return 0 if review.ready_for_human_review else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The normal run writes a readable scope brief and a JSON review report. The test run proves the planner catches missing audience, unsafe markers, and oversized feature lists.

## ⚠️ Common Mistakes

- Treating the scope brief as proof that the utility is finished.
- Adding private screenshots, real names, tokens, or local machine paths.
- Expanding the first version after the checks pass.
- Removing tests for risky cases because the clean path works.
- Claiming publication or job readiness from planning output alone.

## 💡 Reminder

The capstone prepares the project for implementation review. It does not publish, build, or approve the final utility.

## 🧼 Clean-Code Lens

- Keep scope data, validation, formatting, output writing, and CLI handling separate.
- Use dataclasses for stable planning shapes.
- Keep generated files inside a predictable local folder.
- Test blocked cases as carefully as clean cases.
- Make `published: False` explicit in local review output.

## 🧪 Practice Tasks

1. Add a `future_ideas` field and keep it separate from first-version features.
2. Add a warning when there are fewer than two acceptance checks.
3. Add a test for missing privacy notes.
4. Change the output folder name for a different fictional utility.
5. Write three sentences explaining what you would build after this scope is reviewed.

## ✅ Knowledge Check

1. What does this capstone generate?
2. Why does it block unsafe markers?
3. Why does it limit first-version features?
4. What does `published: False` communicate?
5. What does the test mode prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: Markdown scope brief, JSON report, local files
END

QUESTION 2
BEGIN
  CONSIDER: public portfolio, secrets, private personal data
END

QUESTION 3
BEGIN
  CONSIDER: finishable version, reviewable work, scope control
END

QUESTION 4
BEGIN
  CONSIDER: local draft, no approval, no public sharing
END

QUESTION 5
BEGIN
  CONSIDER: clean scope, missing audience, blocked marker, oversized list
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- Project scoping is part of professional portfolio evidence.
- A small useful utility should have one clear workflow and visible limits.
- Privacy, honesty, and acceptance checks belong in the plan before implementation.
- Tests make the scope planner more trustworthy without turning it into final approval.


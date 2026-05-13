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
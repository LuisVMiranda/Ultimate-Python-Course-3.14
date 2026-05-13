from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import unittest


SAFE_OUTPUT_PREFIX = Path("generated")
PRIVATE_MARKERS = ("password", "api key", "secret", "home address", "real customer")
INFLATED_MARKERS = ("guaranteed", "perfect", "production ready", "enterprise grade", "job ready")


@dataclass(frozen=True)
class Decision:
    choice: str
    reason: str
    tradeoff: str
    alternative: str


@dataclass(frozen=True)
class ProjectCaseStudy:
    title: str
    audience: str
    problem: str
    context: str
    decisions: tuple[Decision, ...]
    results: tuple[str, ...]
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    next_steps: tuple[str, ...]
    boundary: str


@dataclass(frozen=True)
class CaseStudyReview:
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def ready_for_feedback(self) -> bool:
        return not self.blockers


def demo_case_study() -> ProjectCaseStudy:
    return ProjectCaseStudy(
        title="Learning Log Validator Case Study",
        audience="A mentor reviewing beginner Python portfolio evidence",
        problem="Fictional learning entries were inconsistent, hard to review, and unsafe to publish without checks.",
        context="The project supports a local study workflow where a learner prepares public progress notes from private practice records.",
        decisions=(
            Decision(
                choice="Use local JSON records",
                reason="The data stays easy to inspect while the learner practices file handling.",
                tradeoff="The project does not support simultaneous multi-user editing.",
                alternative="Use SQLite after the record shape stabilizes.",
            ),
            Decision(
                choice="Separate blockers from warnings",
                reason="The learner can fix unsafe issues before improving style.",
                tradeoff="The review is simple and cannot judge every writing quality issue.",
                alternative="Add a manual mentor-review checklist after the automated report.",
            ),
        ),
        results=(
            "The validator catches missing topics before a public learning log is generated.",
            "The review report separates unsafe blockers from improvement warnings.",
        ),
        evidence=("unittest clean case", "unittest unsafe-marker case", "sample JSON report", "README usage section"),
        limitations=("Local files only", "No account login", "No publication automation"),
        next_steps=("Add CSV export", "Add more README examples", "Ask a mentor to review the draft story"),
        boundary="This case study does not prove hiring readiness, security approval, or production readiness.",
    )


def all_text(study: ProjectCaseStudy) -> str:
    decision_text = []
    for decision in study.decisions:
        decision_text.extend([decision.choice, decision.reason, decision.tradeoff, decision.alternative])
    values = [
        study.title,
        study.audience,
        study.problem,
        study.context,
        study.boundary,
        *decision_text,
        *study.results,
        *study.evidence,
        *study.limitations,
        *study.next_steps,
    ]
    return " ".join(values).lower()


def review_case_study(study: ProjectCaseStudy) -> CaseStudyReview:
    blockers: list[str] = []
    warnings: list[str] = []
    text = all_text(study)

    if len(study.title.split()) < 4:
        blockers.append("title should describe the project and artifact")
    if len(study.audience.split()) < 6:
        blockers.append("audience needs a specific reader")
    if len(study.problem.split()) < 10:
        blockers.append("problem needs workflow context")
    if len(study.context.split()) < 12:
        blockers.append("context needs learner, data, or workflow detail")
    if len(study.decisions) < 2:
        warnings.append("include at least two decisions")
    if len(study.results) < 2:
        blockers.append("include at least two results")
    if len(study.evidence) < 3:
        blockers.append("include at least three evidence items")
    if len(study.limitations) < 2:
        blockers.append("include at least two limitations")
    if len(study.next_steps) < 2:
        warnings.append("include at least two next steps")
    if "does not prove" not in study.boundary.lower():
        blockers.append("boundary should state what the story does not prove")

    for index, decision in enumerate(study.decisions, start=1):
        if len(decision.tradeoff.split()) < 7:
            warnings.append(f"decision {index} tradeoff needs more detail")
        if len(decision.alternative.split()) < 5:
            warnings.append(f"decision {index} alternative needs more detail")

    for marker in PRIVATE_MARKERS:
        if marker in text:
            blockers.append(f"private or unsafe marker found: {marker}")
    for marker in INFLATED_MARKERS:
        if marker in text:
            blockers.append(f"inflated claim marker found: {marker}")

    return CaseStudyReview(tuple(blockers), tuple(warnings))


def bullet_list(items: tuple[str, ...]) -> str:
    return "\n".join(f"- {item}" for item in items)


def render_case_study(study: ProjectCaseStudy, review: CaseStudyReview) -> str:
    decision_sections = []
    for decision in study.decisions:
        decision_sections.append(
            "\n".join(
                [
                    f"### {decision.choice}",
                    f"- Reason: {decision.reason}",
                    f"- Tradeoff: {decision.tradeoff}",
                    f"- Alternative considered: {decision.alternative}",
                ]
            )
        )

    return f"""# {study.title}

## Audience

{study.audience}

## Problem

{study.problem}

## Context

{study.context}

## Decisions and Tradeoffs

{chr(10).join(decision_sections)}

## Results

{bullet_list(study.results)}

## Evidence

{bullet_list(study.evidence)}

## Limitations

{bullet_list(study.limitations)}

## Next Steps

{bullet_list(study.next_steps)}

## Boundary

{study.boundary}

## Review Status

- Ready for feedback: {review.ready_for_feedback}
- Blockers: {len(review.blockers)}
- Warnings: {len(review.warnings)}
"""


def safe_output_dir(path_text: str) -> Path:
    output_dir = Path(path_text)
    if output_dir.is_absolute() or output_dir.parts[:1] != SAFE_OUTPUT_PREFIX.parts:
        raise ValueError("Output directory must be relative and stay under generated/.")
    return output_dir


def write_outputs(output_dir: Path, study: ProjectCaseStudy, review: CaseStudyReview) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "case-study.md").write_text(render_case_study(study, review), encoding="utf-8")
    report = {
        "ready_for_feedback": review.ready_for_feedback,
        "blockers": list(review.blockers),
        "warnings": list(review.warnings),
        "evidence_count": len(study.evidence),
        "published": False,
        "hiring_proof": False,
    }
    (output_dir / "case-study-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


class CaseStudyCapstoneTests(unittest.TestCase):
    def test_demo_case_study_is_ready_for_feedback(self) -> None:
        review = review_case_study(demo_case_study())
        self.assertTrue(review.ready_for_feedback)

    def test_private_marker_blocks_story(self) -> None:
        study = ProjectCaseStudy(
            title="Learning Log Validator Case Study",
            audience="A mentor reviewing beginner Python portfolio evidence",
            problem="Fictional learning entries were inconsistent, hard to review, and unsafe to publish without checks.",
            context="The story mentions a real customer workflow by mistake.",
            decisions=demo_case_study().decisions,
            results=demo_case_study().results,
            evidence=demo_case_study().evidence,
            limitations=demo_case_study().limitations,
            next_steps=demo_case_study().next_steps,
            boundary=demo_case_study().boundary,
        )
        review = review_case_study(study)
        self.assertIn("private or unsafe marker found: real customer", review.blockers)

    def test_inflated_marker_blocks_story(self) -> None:
        study = ProjectCaseStudy(
            title="Learning Log Validator Case Study",
            audience="A mentor reviewing beginner Python portfolio evidence",
            problem="Fictional learning entries were inconsistent, hard to review, and unsafe to publish without checks.",
            context="The project is a local learning workflow for practice records.",
            decisions=demo_case_study().decisions,
            results=("This project is production ready for every team.", "It creates a report."),
            evidence=demo_case_study().evidence,
            limitations=demo_case_study().limitations,
            next_steps=demo_case_study().next_steps,
            boundary=demo_case_study().boundary,
        )
        review = review_case_study(study)
        self.assertIn("inflated claim marker found: production ready", review.blockers)

    def test_weak_evidence_blocks_story(self) -> None:
        study = ProjectCaseStudy(
            title="Learning Log Validator Case Study",
            audience="A mentor reviewing beginner Python portfolio evidence",
            problem="Fictional learning entries were inconsistent, hard to review, and unsafe to publish without checks.",
            context="The project supports a local study workflow for public progress notes.",
            decisions=demo_case_study().decisions,
            results=demo_case_study().results,
            evidence=("screenshot",),
            limitations=demo_case_study().limitations,
            next_steps=demo_case_study().next_steps,
            boundary=demo_case_study().boundary,
        )
        review = review_case_study(study)
        self.assertIn("include at least three evidence items", review.blockers)

    def test_output_directory_must_stay_generated(self) -> None:
        with self.assertRaises(ValueError):
            safe_output_dir("C:/Users/Admin/private-case-study")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a local technical case-study draft.")
    parser.add_argument("--output", default="generated/month07-career-case-study")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(CaseStudyCapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    study = demo_case_study()
    review = review_case_study(study)
    output_dir = safe_output_dir(args.output)
    write_outputs(output_dir, study, review)
    print(f"Case study ready for feedback: {review.ready_for_feedback}")
    print(f"Wrote {output_dir / 'case-study.md'}")
    return 0 if review.ready_for_feedback else 1


if __name__ == "__main__":
    raise SystemExit(main())
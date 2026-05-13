from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import unittest


REQUIRED_HEADINGS = (
    "# ",
    "## Project Summary",
    "## Features",
    "## Prerequisites",
    "## Setup",
    "## Usage",
    "## Example Output",
    "## Evidence",
    "## Limitations",
    "## Privacy Notes",
    "## Next Steps",
)
PRIVATE_MARKERS = ("password", "secret", "token", ".env", "customer:", "home address")
INFLATED_CLAIMS = ("production ready", "guaranteed", "expert", "unbreakable")


@dataclass(frozen=True)
class ProjectFacts:
    name: str
    audience: str
    purpose: str
    features: tuple[str, ...]
    prerequisites: tuple[str, ...]
    setup_steps: tuple[str, ...]
    usage_steps: tuple[str, ...]
    example_output: str
    evidence: tuple[str, ...]
    limitations: tuple[str, ...]
    privacy_notes: tuple[str, ...]
    next_steps: tuple[str, ...]


@dataclass(frozen=True)
class ReadmeReview:
    missing_headings: tuple[str, ...]
    blocked_terms: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def ready_for_human_review(self) -> bool:
        return not self.missing_headings and not self.blocked_terms


def demo_project() -> ProjectFacts:
    return ProjectFacts(
        name="Study Ledger",
        audience="Python learners",
        purpose="turn local practice entries into a safe public learning log",
        features=(
            "Validates required entry fields.",
            "Generates a Markdown learning log from fictional local data.",
            "Writes a JSON review report before public sharing.",
        ),
        prerequisites=("Python 3.14", "A local practice folder"),
        setup_steps=(
            "Create a project folder.",
            "Place the script in the project folder.",
            "Keep generated output inside the local generated folder.",
        ),
        usage_steps=(
            "Run the script to create a README draft and review report.",
            "Run the test mode before revising the README.",
            "Read the generated files before committing anything.",
        ),
        example_output="generated/month02-career-readme-capstone/README_DRAFT.md",
        evidence=(
            "Unit tests cover clean content, missing headings, and private markers.",
            "The script writes a JSON report with revision blockers.",
        ),
        limitations=(
            "Local-only learning project.",
            "Does not publish files or run Git commands.",
            "Does not prove production readiness.",
        ),
        privacy_notes=(
            "Use fictional sample data only.",
            "Do not include credentials, private paths, or real personal data.",
        ),
        next_steps=(
            "Add screenshots after checking that they reveal no private data.",
            "Ask a reviewer whether the setup instructions are clear.",
        ),
    )


def bullets(items: tuple[str, ...]) -> str:
    return "".join(f"- {item}\n" for item in items)


def generate_readme(facts: ProjectFacts) -> str:
    return (
        f"# {facts.name}\n\n"
        "## Project Summary\n\n"
        f"{facts.name} helps {facts.audience} {facts.purpose}.\n\n"
        "## Features\n\n"
        f"{bullets(facts.features)}\n"
        "## Prerequisites\n\n"
        f"{bullets(facts.prerequisites)}\n"
        "## Setup\n\n"
        f"{bullets(facts.setup_steps)}\n"
        "## Usage\n\n"
        f"{bullets(facts.usage_steps)}\n"
        "## Example Output\n\n"
        f"- `{facts.example_output}`\n\n"
        "## Evidence\n\n"
        f"{bullets(facts.evidence)}\n"
        "## Limitations\n\n"
        f"{bullets(facts.limitations)}\n"
        "## Privacy Notes\n\n"
        f"{bullets(facts.privacy_notes)}\n"
        "## Next Steps\n\n"
        f"{bullets(facts.next_steps)}"
    )


def review_readme(markdown: str) -> ReadmeReview:
    lowered = markdown.lower()
    missing = tuple(heading for heading in REQUIRED_HEADINGS if heading not in markdown)
    blocked = tuple(
        term for term in PRIVATE_MARKERS + INFLATED_CLAIMS if term in lowered
    )
    warnings: list[str] = []
    if len(markdown.split()) < 120:
        warnings.append("README may be too thin for portfolio review")
    if "fictional" not in lowered:
        warnings.append("README should state whether sample data is fictional")
    return ReadmeReview(
        missing_headings=missing,
        blocked_terms=blocked,
        warnings=tuple(warnings),
    )


def write_outputs(output_dir: Path, markdown: str, review: ReadmeReview) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "README_DRAFT.md").write_text(markdown, encoding="utf-8")
    report = {
        "ready_for_human_review": review.ready_for_human_review,
        "missing_headings": list(review.missing_headings),
        "blocked_terms": list(review.blocked_terms),
        "warnings": list(review.warnings),
        "published": False,
    }
    (output_dir / "readme-review-report.json").write_text(
        json.dumps(report, indent=2),
        encoding="utf-8",
    )


class PolishedReadmeTests(unittest.TestCase):
    def test_generated_readme_is_ready_for_human_review(self) -> None:
        markdown = generate_readme(demo_project())
        review = review_readme(markdown)
        self.assertTrue(review.ready_for_human_review)

    def test_missing_usage_heading_is_reported(self) -> None:
        markdown = generate_readme(demo_project()).replace("## Usage", "## How To Run")
        review = review_readme(markdown)
        self.assertIn("## Usage", review.missing_headings)

    def test_private_marker_blocks_review(self) -> None:
        markdown = generate_readme(demo_project()) + "\nStore the token in notes.\n"
        review = review_readme(markdown)
        self.assertIn("token", review.blocked_terms)

    def test_inflated_claim_blocks_review(self) -> None:
        markdown = generate_readme(demo_project()) + "\nThis is production ready.\n"
        review = review_readme(markdown)
        self.assertIn("production ready", review.blocked_terms)

    def test_report_keeps_publication_boundary(self) -> None:
        markdown = generate_readme(demo_project())
        review = review_readme(markdown)
        self.assertFalse(bool(review.missing_headings))
        self.assertTrue(review.ready_for_human_review)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate and review a local README draft.")
    parser.add_argument("--output", default="generated/month02-career-readme-capstone")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PolishedReadmeTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    markdown = generate_readme(demo_project())
    review = review_readme(markdown)
    write_outputs(Path(args.output), markdown, review)
    print(f"README ready for human review: {review.ready_for_human_review}")
    return 0 if review.ready_for_human_review else 1


if __name__ == "__main__":
    raise SystemExit(main())

# 06 - Polished Project README Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Generate a polished README draft from structured project facts.
- Review the README for required sections, blocked markers, and inflated claims.
- Write a local Markdown draft and JSON review report.
- Test clean, missing-section, and unsafe-content cases with `unittest`.
- Explain why generated README output still needs human review before publishing.

## 🧠 Layman Explanation

This capstone is a small documentation workshop. You give Python structured facts about a fictional project, and it prepares a README draft plus a review report. The script helps you be consistent, but it does not publish anything or pretend to be a professional editor.

Think of it like a careful checklist assistant. It can arrange the draft, catch missing sections, and warn about unsafe words. You still decide whether the README is accurate and clear.

> Mental model: the capstone drafts and checks a README; the learner owns the truth of the README.

## 🌍 Why This Matters

A polished README is one of the most visible pieces of portfolio evidence. It connects code, tests, setup instructions, limitations, privacy, and next steps into one readable document.

This capstone applies the Career and Portfolio Agent, Cybersecurity Agent, Testing and Quality Agent, and Proofreading and Learning Experience Agent together. It keeps the project local-only, uses fictional data, blocks private markers, includes deterministic tests, and avoids inflated career claims.

## 📚 Concept Walkthrough

| Capstone Part | Evidence Produced | Review Purpose |
|---|---|---|
| Project facts | Structured dataclass | Keep README content consistent |
| Markdown generator | `README_DRAFT.md` | Produce a readable project page |
| README reviewer | Problem list and readiness flag | Catch missing sections and risky language |
| JSON report | `readme-review-report.json` | Record revision feedback |
| Unit tests | `--test` mode | Prove clean and blocked cases behave predictably |

## 💻 Code Example

Run this script from a practice folder. It writes controlled output under `generated/month02-career-readme-capstone/`.

```python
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
```

The normal run writes a README draft and review report. The test run proves the reviewer catches missing usage guidance, private markers, and inflated claims.

## ⚠️ Common Mistakes

- Publishing the generated README without reading it.
- Treating `ready_for_human_review` as final approval.
- Including private screenshots, real names, tokens, or local paths.
- Claiming production readiness because a README looks polished.
- Writing setup instructions that only work on the author's machine.

## 💡 Reminder

A polished README should make the project easier to inspect, not easier to exaggerate.

## 🧼 Clean-Code Lens

- Keep project facts, Markdown generation, review, output writing, and CLI handling separate.
- Use dataclasses for stable content shapes.
- Keep generated files inside a predictable local folder.
- Include tests for blocked cases, not only the clean path.
- Make `published: False` explicit until a human reviews the output.

## 🧪 Practice Tasks

1. Add a `Troubleshooting` section to `ProjectFacts`, `generate_readme()`, and `REQUIRED_HEADINGS`.
2. Add a warning when the README has no link to tests or sample output.
3. Add a test for a missing `## Privacy Notes` section.
4. Rewrite the generated project summary for a mentor instead of a public portfolio visitor.
5. Explain what you would check manually before committing `README_DRAFT.md`.

## ✅ Knowledge Check

1. Why does this capstone use structured project facts?
2. Why does the review block private markers?
3. What does `published: False` communicate?
4. Why are warning messages separate from blockers?
5. What does the test mode prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: consistency, reusable fields, formatter input
END

QUESTION 2
BEGIN
  CONSIDER: public repository, secrets, private data
END

QUESTION 3
BEGIN
  CONSIDER: local draft, human review, no automatic sharing
END

QUESTION 4
BEGIN
  CONSIDER: must fix, should improve, revision priority
END

QUESTION 5
BEGIN
  CONSIDER: clean draft, missing heading, private marker, inflated claim
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- A polished README connects purpose, setup, usage, evidence, limitations, and privacy.
- Generated documentation still needs human review.
- Privacy and honesty checks belong in portfolio tooling.
- Tests make the README reviewer more trustworthy.

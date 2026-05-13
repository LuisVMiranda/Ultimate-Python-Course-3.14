# 06 - Portfolio Homepage Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local static portfolio homepage generator.
- Validate profile, navigation, project cards, evidence, limitations, and public boundaries.
- Escape text before rendering HTML.
- Generate a local HTML page and JSON validation report.
- Run deterministic tests for clean and unsafe portfolio data.

## 🧠 Layman Explanation

This capstone builds the front page of your portfolio workshop. The page introduces the learner, lists project evidence, shows limitations, and gives a professional contact path.

The script does not deploy anything. It creates a local draft that you can inspect, revise, and later adapt when you are ready to publish.

> Mental model: a portfolio homepage is a reviewed map to your work, not proof that the work is finished.

## 🌍 Why This Matters

Employability evidence needs organization. A homepage can help a reviewer choose where to look first, but only if the page is honest, safe, accessible enough to scan, and connected to real project evidence.

This capstone applies the Career and Portfolio Agent, Cybersecurity Agent, Testing and Quality Agent, and Proofreading and Learning Experience Agent together. It keeps sample content fictional, validates privacy boundaries, tests unsafe cases, escapes HTML text, and avoids inflated claims.

## 📚 Concept Walkthrough

| Capstone Part | Evidence Produced | Review Purpose |
|---|---|---|
| Portfolio profile | Name, headline, summary, contact | Sets honest audience context |
| Project cards | Problem, evidence, limitation, next step | Makes work inspectable |
| Validation rules | Blockers and warnings | Catches unsafe or weak content |
| HTML output | `index.html` | Creates a local homepage draft |
| JSON report | `portfolio-report.json` | Preserves machine-readable findings |
| Test mode | `--test` | Proves clean, missing, and unsafe cases |

## 💻 Code Example

Run this script from a practice folder. It writes controlled output under `generated/month06-career-portfolio/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import html
import json
import unittest


SAFE_OUTPUT_PREFIX = Path("generated")
BLOCKED_MARKERS = ("password", "api key", "home address", "real customer", "production ready", "guaranteed")
VALID_STATUSES = {"draft", "learning", "ready for feedback"}


@dataclass(frozen=True)
class ProjectCard:
    title: str
    problem: str
    evidence: tuple[str, ...]
    limitation: str
    next_step: str
    status: str


@dataclass(frozen=True)
class PortfolioProfile:
    display_name: str
    headline: str
    summary: str
    contact_label: str
    contact_href: str
    projects: tuple[ProjectCard, ...]


@dataclass(frozen=True)
class PortfolioReview:
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def ready_for_feedback(self) -> bool:
        return not self.blockers


def demo_profile() -> PortfolioProfile:
    return PortfolioProfile(
        display_name="Alex Rivera",
        headline="Python learner building small local project evidence",
        summary=(
            "This fictional portfolio index organizes Python learning projects, "
            "README evidence, tests, and honest limitations for mentor feedback."
        ),
        contact_label="Request professional portfolio feedback",
        contact_href="mailto:portfolio@example.com",
        projects=(
            ProjectCard(
                title="Learning Log Validator",
                problem="Checks fictional study entries before saving a local JSON report.",
                evidence=("README setup section", "unittest checks for empty topics and negative minutes"),
                limitation="Local file workflow only; no accounts or synchronization.",
                next_step="Add a CSV export after the validation rules are reviewed.",
                status="ready for feedback",
            ),
            ProjectCard(
                title="Project Scope Planner",
                problem="Turns fictional project ideas into scope cards with risks and acceptance checks.",
                evidence=("scope checklist report", "tests for missing users and vague outcomes"),
                limitation="Planning aid only; it does not estimate real delivery dates.",
                next_step="Add examples for one web project and one automation project.",
                status="learning",
            ),
        ),
    )


def combined_text(profile: PortfolioProfile) -> str:
    values = [profile.display_name, profile.headline, profile.summary, profile.contact_label, profile.contact_href]
    for project in profile.projects:
        values.extend([project.title, project.problem, project.limitation, project.next_step, project.status, *project.evidence])
    return " ".join(values).lower()


def blocked_marker(text: str) -> str:
    for marker in BLOCKED_MARKERS:
        if marker in text:
            return marker
    return ""


def review_profile(profile: PortfolioProfile) -> PortfolioReview:
    blockers: list[str] = []
    warnings: list[str] = []

    if len(profile.display_name.split()) < 2:
        blockers.append("display name should be readable")
    if len(profile.headline.split()) < 6:
        blockers.append("headline needs a clear learning focus")
    if len(profile.summary.split()) < 16:
        blockers.append("summary needs project context and audience")
    if not profile.contact_href.startswith("mailto:"):
        blockers.append("contact link should use a professional mailto example in this lesson")
    if len(profile.projects) < 2:
        blockers.append("include at least two project cards")

    for project in profile.projects:
        if len(project.problem.split()) < 8:
            blockers.append(f"{project.title}: problem statement is too vague")
        if len(project.evidence) < 2:
            blockers.append(f"{project.title}: include at least two evidence items")
        if not project.limitation.strip():
            blockers.append(f"{project.title}: include one limitation")
        if not project.next_step.strip():
            blockers.append(f"{project.title}: include one next step")
        if project.status not in VALID_STATUSES:
            blockers.append(f"{project.title}: status is not realistic for this stage")
        if not any("test" in item.lower() or "readme" in item.lower() or "report" in item.lower() for item in project.evidence):
            warnings.append(f"{project.title}: evidence should mention README, tests, or a report")

    marker = blocked_marker(combined_text(profile))
    if marker:
        blockers.append(f"blocked public marker found: {marker}")

    return PortfolioReview(tuple(blockers), tuple(warnings))


def safe_output_dir(path_text: str) -> Path:
    output_dir = Path(path_text)
    if output_dir.is_absolute() or output_dir.parts[:1] != SAFE_OUTPUT_PREFIX.parts:
        raise ValueError("Output directory must be relative and stay under generated/.")
    return output_dir


def render_project(project: ProjectCard) -> str:
    evidence_items = "\n".join(f"          <li>{html.escape(item)}</li>" for item in project.evidence)
    return f"""
      <article class="project-card">
        <h2>{html.escape(project.title)}</h2>
        <p><strong>Problem:</strong> {html.escape(project.problem)}</p>
        <p><strong>Status:</strong> {html.escape(project.status)}</p>
        <h3>Evidence</h3>
        <ul>
{evidence_items}
        </ul>
        <p><strong>Current limitation:</strong> {html.escape(project.limitation)}</p>
        <p><strong>Next step:</strong> {html.escape(project.next_step)}</p>
      </article>
    """


def render_homepage(profile: PortfolioProfile, review: PortfolioReview) -> str:
    projects_html = "\n".join(render_project(project) for project in profile.projects)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(profile.display_name)} - Python Portfolio</title>
</head>
<body>
  <main>
    <h1>{html.escape(profile.display_name)}</h1>
    <p>{html.escape(profile.headline)}</p>
    <p>{html.escape(profile.summary)}</p>
    <nav aria-label="Portfolio sections">
      <a href="#projects">Review project evidence</a>
      <a href="#contact">Request feedback</a>
    </nav>
    <section id="projects" aria-label="Project evidence">
{projects_html}
    </section>
    <section id="contact">
      <h2>Contact</h2>
      <p><a href="{html.escape(profile.contact_href)}">{html.escape(profile.contact_label)}</a></p>
      <p>Draft status: ready for feedback is {review.ready_for_feedback}.</p>
    </section>
  </main>
</body>
</html>
"""


def write_outputs(output_dir: Path, profile: PortfolioProfile, review: PortfolioReview) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "index.html").write_text(render_homepage(profile, review), encoding="utf-8")
    report = {
        "ready_for_feedback": review.ready_for_feedback,
        "blockers": list(review.blockers),
        "warnings": list(review.warnings),
        "project_count": len(profile.projects),
        "published": False,
        "hiring_proof": False,
    }
    (output_dir / "portfolio-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


class PortfolioHomepageTests(unittest.TestCase):
    def test_demo_profile_is_ready_for_feedback(self) -> None:
        review = review_profile(demo_profile())
        self.assertTrue(review.ready_for_feedback)

    def test_unsafe_marker_blocks_homepage(self) -> None:
        profile = PortfolioProfile(
            display_name="Alex Rivera",
            headline="Python learner building small local project evidence",
            summary="This fictional portfolio includes a real customer dashboard summary for feedback.",
            contact_label="Request professional portfolio feedback",
            contact_href="mailto:portfolio@example.com",
            projects=demo_profile().projects,
        )
        review = review_profile(profile)
        self.assertIn("blocked public marker found: real customer", review.blockers)

    def test_project_needs_evidence(self) -> None:
        weak_project = ProjectCard(
            title="Learning Tool",
            problem="Helps learners organize fictional Python practice records locally.",
            evidence=("screenshot",),
            limitation="Local draft only.",
            next_step="Add tests.",
            status="learning",
        )
        profile = PortfolioProfile(
            display_name="Alex Rivera",
            headline="Python learner building small local project evidence",
            summary="This fictional portfolio organizes practice projects for mentor feedback.",
            contact_label="Request professional portfolio feedback",
            contact_href="mailto:portfolio@example.com",
            projects=(weak_project, demo_profile().projects[0]),
        )
        review = review_profile(profile)
        self.assertIn("Learning Tool: include at least two evidence items", review.blockers)

    def test_output_directory_must_stay_generated(self) -> None:
        with self.assertRaises(ValueError):
            safe_output_dir("C:/Users/Admin/private-portfolio")

    def test_html_output_escapes_project_text(self) -> None:
        project = ProjectCard(
            title="<Learning Log>",
            problem="Checks fictional study entries before saving a local JSON report.",
            evidence=("README setup section", "tests for validation"),
            limitation="Local file workflow only.",
            next_step="Add CSV export.",
            status="learning",
        )
        html_text = render_project(project)
        self.assertIn("&lt;Learning Log&gt;", html_text)
        self.assertNotIn("<Learning Log>", html_text)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a local draft portfolio homepage.")
    parser.add_argument("--output", default="generated/month06-career-portfolio")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PortfolioHomepageTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    profile = demo_profile()
    review = review_profile(profile)
    output_dir = safe_output_dir(args.output)
    write_outputs(output_dir, profile, review)
    print(f"Portfolio homepage ready for feedback: {review.ready_for_feedback}")
    print(f"Wrote {output_dir / 'index.html'}")
    return 0 if review.ready_for_feedback else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The normal run writes a local homepage and report. The test run proves the validator catches unsafe public markers, weak evidence, unsafe output paths, and unsafe HTML rendering.

## ⚠️ Common Mistakes

- Publishing the generated page before reviewing every project claim.
- Including real private data in screenshots, links, or summaries.
- Forgetting to escape project text before rendering HTML.
- Calling the portfolio proof of hiring readiness.
- Writing output outside a controlled generated folder.

## 💡 Reminder

The capstone creates a draft homepage for feedback. It does not publish, approve, certify, or guarantee the portfolio.

## 🧼 Clean-Code Lens

- Keep data models, validation, rendering, file output, CLI handling, and tests separate.
- Use `html.escape()` for every text value inserted into HTML.
- Keep output paths relative and under `generated/`.
- Test unsafe cases as carefully as clean cases.
- Preserve honest report fields such as `published: False` and `hiring_proof: False`.

## 🧪 Practice Tasks

1. Add a `repo_label` and `repo_href` to each project card.
2. Add validation that only allows `https://` or `#` project links.
3. Add a warning when a project has no README evidence.
4. Add a simple CSS file under the generated folder.
5. Write three sentences explaining what a mentor should review first.

## ✅ Knowledge Check

1. What files does this capstone generate?
2. Why does the script escape text before rendering HTML?
3. Why must output stay under `generated/`?
4. What does `hiring_proof: False` communicate?
5. What does test mode prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: index.html, portfolio-report.json, local generated folder
END

QUESTION 2
BEGIN
  CONSIDER: text not markup, special characters, safer static output
END

QUESTION 3
BEGIN
  CONSIDER: predictable local output, privacy, cleanup, no private paths
END

QUESTION 4
BEGIN
  CONSIDER: honest boundary, portfolio evidence, no guarantee, no approval
END

QUESTION 5
BEGIN
  CONSIDER: clean profile, unsafe marker, weak evidence, unsafe path, escaped text
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: html](https://docs.python.org/3.14/library/html.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- A portfolio homepage should organize evidence, not inflate it.
- Static HTML generation is useful when validation and escaping are built in.
- Local reports and tests make the homepage easier to revise before publication.
- A draft homepage prepares feedback; it does not prove job readiness.


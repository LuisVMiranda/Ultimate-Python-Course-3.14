# 06 - Self-Review Checklist Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local self-review checklist generator for a fictional portfolio change.
- Generate a Markdown checklist and JSON review report.
- Validate summaries, tests, documentation notes, private markers, risky paths, and risk levels.
- Run deterministic `unittest` checks for clean and risky review packs.
- Explain why self-review prepares feedback but does not replace human review.

## 🧠 Layman Explanation

This capstone is a final inspection before showing work to someone else. You describe a small fictional change, and Python checks whether your review evidence is clear enough for a human to inspect.

The script does not open a pull request, publish code, contact GitHub, approve work, or prove job readiness. It creates a local review pack that helps you revise before asking for feedback.

> Mental model: a self-review pack turns "I think it is ready" into visible evidence and open questions.

## 🌍 Why This Matters

Portfolio projects become stronger when learners can show not only the finished code, but also the judgment behind it. A review pack demonstrates scope control, test awareness, privacy awareness, and honest limitation language.

This capstone applies the Career and Portfolio Agent, Cybersecurity Agent, Testing and Quality Agent, and Proofreading and Learning Experience Agent together. It keeps examples fictional and local, blocks unsafe markers, includes deterministic tests, and avoids inflated approval claims.

## 📚 Concept Walkthrough

| Capstone Part | Evidence Produced | Review Purpose |
|---|---|---|
| Change record | Structured summary of changed files | Make scope visible |
| Review rules | Blockers and warnings | Catch missing evidence |
| Markdown checklist | `self-review-checklist.md` | Give a human reviewer readable context |
| JSON report | `self-review-report.json` | Preserve machine-readable findings |
| Test mode | `--test` | Prove clean, missing, unsafe, and high-risk cases |

## 💻 Code Example

Run this script from a practice folder. It writes controlled output under `generated/month05-career-self-review/`.

```python
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
import argparse
import json
import unittest


VALID_RISKS = {"low", "medium", "high"}
BLOCKED_TERMS = ("password", "secret", "token", ".env", "api_key", "home address", "production ready", "guaranteed")
SAFE_GENERATED_PREFIX = "generated/"


@dataclass(frozen=True)
class ChangedFile:
    path: str
    summary: str
    risk: str
    tests: tuple[str, ...]
    docs_note: str
    privacy_note: str
    output_paths: tuple[str, ...] = ()


@dataclass(frozen=True)
class ReviewPack:
    project_name: str
    review_goal: str
    changed_files: tuple[ChangedFile, ...]
    open_questions: tuple[str, ...]


@dataclass(frozen=True)
class ReviewResult:
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    risk_counts: dict[str, int]

    @property
    def ready_for_human_review(self) -> bool:
        return not self.blockers


def demo_pack() -> ReviewPack:
    return ReviewPack(
        project_name="Fictional Learning Log",
        review_goal="Prepare a local validation improvement for mentor feedback.",
        changed_files=(
            ChangedFile(
                path="learning_log.py",
                summary="Rejects empty topics and negative study minutes before writing local output.",
                risk="medium",
                tests=("test_empty_topic_is_rejected", "test_negative_minutes_are_rejected"),
                docs_note="README explains validation limits and local-only use.",
                privacy_note="Examples use fictional learning entries only.",
                output_paths=("generated/month05-career-self-review/self-review-report.json",),
            ),
            ChangedFile(
                path="README.md",
                summary="Documents setup, sample usage, limitations, and fictional data boundaries.",
                risk="low",
                tests=(),
                docs_note="README is the changed documentation evidence.",
                privacy_note="No screenshots, real names, account data, or private paths are included.",
            ),
        ),
        open_questions=(
            "Should the next version export CSV, or is JSON enough for this portfolio stage?",
            "Would a mentor expect one more edge-case test for blank whitespace topics?",
        ),
    )


def combined_text(pack: ReviewPack, change: ChangedFile | None = None) -> str:
    values = [pack.project_name, pack.review_goal, *pack.open_questions]
    if change is not None:
        values.extend(
            [
                change.path,
                change.summary,
                change.risk,
                *change.tests,
                change.docs_note,
                change.privacy_note,
                *change.output_paths,
            ]
        )
    return " ".join(values).lower()


def blocked_marker(text: str) -> str:
    for term in BLOCKED_TERMS:
        if term in text:
            return term
    return ""


def review_change(pack: ReviewPack, change: ChangedFile) -> tuple[str, ...]:
    blockers: list[str] = []
    if not change.path.strip():
        blockers.append("changed file has no path")
    if len(change.summary.split()) < 6:
        blockers.append(f"{change.path}: summary is too vague")
    if change.risk not in VALID_RISKS:
        blockers.append(f"{change.path}: invalid risk level")
    if change.risk in {"medium", "high"} and not change.tests:
        blockers.append(f"{change.path}: medium/high risk change needs test evidence")
    if change.path.endswith(".py") and not change.tests:
        blockers.append(f"{change.path}: Python change needs test evidence")
    if change.path.lower().endswith((".md", "readme.md")) and not change.docs_note.strip():
        blockers.append(f"{change.path}: documentation change needs a docs note")
    if "fictional" not in change.privacy_note.lower() and "private" not in change.privacy_note.lower():
        blockers.append(f"{change.path}: privacy note is too weak")
    for output_path in change.output_paths:
        if not output_path.startswith(SAFE_GENERATED_PREFIX):
            blockers.append(f"{change.path}: output path should stay under generated/")
    marker = blocked_marker(combined_text(pack, change))
    if marker:
        blockers.append(f"{change.path}: blocked marker found: {marker}")
    return tuple(blockers)


def review_pack(pack: ReviewPack) -> ReviewResult:
    blockers: list[str] = []
    warnings: list[str] = []
    if len(pack.project_name.split()) < 2:
        blockers.append("project name is too vague")
    if len(pack.review_goal.split()) < 6:
        blockers.append("review goal is too vague")
    if not pack.changed_files:
        blockers.append("review pack has no changed files")
    for change in pack.changed_files:
        blockers.extend(review_change(pack, change))
    risk_counts = Counter(change.risk for change in pack.changed_files)
    if risk_counts["high"] and not pack.open_questions:
        warnings.append("High-risk changes should include open questions for human review.")
    if not any(change.path.lower().endswith(("readme.md", ".md")) for change in pack.changed_files):
        warnings.append("No documentation file is included in this review pack.")
    marker = blocked_marker(combined_text(pack))
    if marker:
        blockers.append(f"review pack text contains blocked marker: {marker}")
    return ReviewResult(tuple(blockers), tuple(warnings), dict(risk_counts))


def bullet_list(items: tuple[str, ...] | list[str]) -> str:
    if not items:
        return "- None\n"
    return "".join(f"- {item}\n" for item in items)


def format_markdown(pack: ReviewPack, result: ReviewResult) -> str:
    lines = [
        "# Self-Review Checklist",
        "",
        f"Project: {pack.project_name}",
        f"Goal: {pack.review_goal}",
        f"Ready for human review: {result.ready_for_human_review}",
        "",
        "## Changed Files",
        "",
    ]
    for change in pack.changed_files:
        lines.extend(
            [
                f"### {change.path}",
                "",
                f"- Risk: {change.risk}",
                f"- Summary: {change.summary}",
                "- Tests:",
                bullet_list(change.tests),
                f"- Docs note: {change.docs_note or 'Missing'}",
                f"- Privacy note: {change.privacy_note or 'Missing'}",
                "- Output paths:",
                bullet_list(change.output_paths),
                "",
            ]
        )
    lines.extend(
        [
            "## Open Questions",
            "",
            bullet_list(pack.open_questions),
            "## Blockers",
            "",
            bullet_list(list(result.blockers)),
            "## Warnings",
            "",
            bullet_list(list(result.warnings)),
        ]
    )
    return "\n".join(lines)


def write_outputs(output_dir: Path, pack: ReviewPack, result: ReviewResult) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    checklist = format_markdown(pack, result)
    (output_dir / "self-review-checklist.md").write_text(checklist, encoding="utf-8")
    report = {
        "project_name": pack.project_name,
        "ready_for_human_review": result.ready_for_human_review,
        "blockers": list(result.blockers),
        "warnings": list(result.warnings),
        "risk_counts": result.risk_counts,
        "published": False,
        "approved": False,
    }
    (output_dir / "self-review-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


class SelfReviewCapstoneTests(unittest.TestCase):
    def test_demo_pack_is_ready_for_human_review(self) -> None:
        result = review_pack(demo_pack())
        self.assertTrue(result.ready_for_human_review)

    def test_medium_risk_python_change_needs_tests(self) -> None:
        pack = ReviewPack(
            project_name="Fictional Utility",
            review_goal="Prepare validation change for human review.",
            changed_files=(
                ChangedFile(
                    path="utility.py",
                    summary="Changes validation behavior for local fictional entries.",
                    risk="medium",
                    tests=(),
                    docs_note="README explains the validation change.",
                    privacy_note="Use fictional sample entries only.",
                ),
            ),
            open_questions=("Is one extra edge-case test needed?",),
        )
        result = review_pack(pack)
        self.assertIn("utility.py: medium/high risk change needs test evidence", result.blockers)

    def test_blocked_private_marker_stops_review(self) -> None:
        pack = ReviewPack(
            project_name="Fictional Utility",
            review_goal="Prepare local review evidence before mentor feedback.",
            changed_files=(
                ChangedFile(
                    path="README.md",
                    summary="Documents setup with a token example for convenience.",
                    risk="low",
                    tests=(),
                    docs_note="README changed.",
                    privacy_note="Use fictional examples only.",
                ),
            ),
            open_questions=(),
        )
        result = review_pack(pack)
        self.assertIn("README.md: blocked marker found: token", result.blockers)

    def test_output_path_must_stay_generated(self) -> None:
        pack = ReviewPack(
            project_name="Fictional Utility",
            review_goal="Prepare local generated evidence for mentor review.",
            changed_files=(
                ChangedFile(
                    path="review.py",
                    summary="Writes a review report for fictional project changes.",
                    risk="medium",
                    tests=("test_report_is_written",),
                    docs_note="README explains generated report output.",
                    privacy_note="Use fictional project data only.",
                    output_paths=("C:/Users/Admin/private-report.json",),
                ),
            ),
            open_questions=("Should reports include warnings separately?",),
        )
        result = review_pack(pack)
        self.assertIn("review.py: output path should stay under generated/", result.blockers)

    def test_vague_review_goal_blocks_review(self) -> None:
        pack = ReviewPack(
            project_name="Fictional Utility",
            review_goal="Review stuff.",
            changed_files=demo_pack().changed_files,
            open_questions=(),
        )
        result = review_pack(pack)
        self.assertIn("review goal is too vague", result.blockers)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local self-review checklist pack.")
    parser.add_argument("--output", default="generated/month05-career-self-review")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(SelfReviewCapstoneTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    pack = demo_pack()
    result = review_pack(pack)
    write_outputs(Path(args.output), pack, result)
    print(f"Self-review ready for human review: {result.ready_for_human_review}")
    return 0 if result.ready_for_human_review else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The normal run writes a readable Markdown checklist and JSON report. The test run proves the checker catches missing tests, unsafe markers, unsafe output paths, and vague goals.

## ⚠️ Common Mistakes

- Treating the local report as approval.
- Including real names, account details, private paths, or token-like values.
- Calling a high-risk change ready without tests or open questions.
- Letting generated output write outside a controlled folder.
- Publishing review notes that exaggerate project quality.

## 💡 Reminder

The capstone prepares review evidence. It does not publish code, approve code, or prove employment readiness.

## 🧼 Clean-Code Lens

- Keep changed-file data, review rules, formatting, output writing, CLI handling, and tests separate.
- Use constants for allowed risk levels and blocked markers.
- Keep generated output under a predictable local folder.
- Test unsafe cases as carefully as clean cases.
- Make `published: False` and `approved: False` explicit.

## 🧪 Practice Tasks

1. Add a `reviewer_request` field that asks for one specific kind of feedback.
2. Add a warning when more than three files are changed.
3. Add a test for a missing documentation note.
4. Add a `manual_checks` section to the Markdown output.
5. Write three sentences explaining how this review pack would help a mentor.

## ✅ Knowledge Check

1. What files does this capstone generate?
2. Why does a medium-risk Python change need test evidence?
3. Why does the report include `approved: False`?
4. Why are output paths restricted to `generated/`?
5. What does test mode prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: Markdown checklist, JSON report, local generated folder
END

QUESTION 2
BEGIN
  CONSIDER: behavior change, regression risk, evidence
END

QUESTION 3
BEGIN
  CONSIDER: honest boundary, self-review only, human approval absent
END

QUESTION 4
BEGIN
  CONSIDER: predictable local output, privacy, cleanup, no private paths
END

QUESTION 5
BEGIN
  CONSIDER: clean pack, missing tests, blocked marker, unsafe path, vague goal
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

## 🧭 Takeaways

- Self-review is part of portfolio professionalism.
- Useful review packs include scope, risk, evidence, questions, blockers, and warnings.
- Automated checks catch repeated safety and evidence problems without replacing human judgment.
- A local self-review pack prepares feedback; it does not publish or approve the project.


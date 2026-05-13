# 06 - Managed Project Board Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local project board planner for a fictional portfolio project.
- Generate a Markdown board summary and JSON review report.
- Validate issue cards, labels, milestones, columns, acceptance checks, evidence notes, and privacy markers.
- Run deterministic `unittest` checks for clean and risky board plans.
- Explain why this capstone prepares planning evidence, not public approval.

## 🧠 Layman Explanation

This capstone is a project-board rehearsal. You describe a small fictional project, and Python checks whether the board is clear enough for a human reviewer.

The script does not create live GitHub issues, move real cards, publish a project, or prove job readiness. It helps you practice the thinking behind managed work.

> Mental model: this capstone turns scattered tasks into a local, reviewable project board pack.

## 🌍 Why This Matters

Portfolio projects are easier to trust when the learner can show how work was planned, reviewed, and limited. A managed board is evidence of professional habits: small work items, clear states, acceptance checks, privacy awareness, and honest completion language.

This capstone applies the Career and Portfolio Agent, Cybersecurity Agent, Testing and Quality Agent, and Proofreading and Learning Experience Agent together. It keeps data fictional and local, blocks unsafe markers, uses deterministic tests, and avoids inflated claims.

## 📚 Concept Walkthrough

| Capstone Part | Evidence Produced | Review Purpose |
|---|---|---|
| Issue dataclass | Structured cards | Keep work items consistent |
| Board review | Blockers and warnings | Catch missing or unsafe planning |
| Markdown summary | `project-board-summary.md` | Give a reviewer a readable board |
| JSON report | `project-board-review.json` | Preserve machine-readable findings |
| Test mode | `--test` | Prove clean, missing, unsafe, and overloaded cases |

## 💻 Code Example

Run this script from a practice folder. It writes controlled output under `generated/month04-career-project-board/`.

```python
from dataclasses import dataclass
from pathlib import Path
from collections import Counter, defaultdict
import argparse
import json
import unittest


VALID_COLUMNS = ("Backlog", "Ready", "In Progress", "Review", "Done")
ALLOWED_PRIORITIES = {"p1", "p2", "p3"}
BLOCKED_TERMS = ("password", "secret", "token", ".env", "home address", "production ready", "guaranteed")
MAX_IN_PROGRESS = 2


@dataclass(frozen=True)
class PortfolioIssue:
    title: str
    context: str
    outcome: str
    column: str
    priority: str
    labels: tuple[str, ...]
    milestone: str
    acceptance_checks: tuple[str, ...]
    privacy_note: str
    evidence_note: str = ""


@dataclass(frozen=True)
class BoardReview:
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]
    column_counts: dict[str, int]
    milestone_counts: dict[str, int]

    @property
    def ready_for_human_review(self) -> bool:
        return not self.blockers


def demo_issues() -> tuple[PortfolioIssue, ...]:
    return (
        PortfolioIssue(
            title="Validate learning log entries",
            context="The local fictional learning log should reject incomplete records.",
            outcome="Return clear messages for missing topic and negative minutes.",
            column="Done",
            priority="p2",
            labels=("type:test", "size:small", "risk:data-quality"),
            milestone="Learning Log Reviewable Version",
            acceptance_checks=("Missing topic is rejected.", "Negative minutes are rejected."),
            privacy_note="Use fictional practice entries only.",
            evidence_note="Validation checks pass in local test mode.",
        ),
        PortfolioIssue(
            title="Draft README limitation note",
            context="The portfolio README should avoid inflated claims.",
            outcome="State that the utility is local-only practice evidence.",
            column="Review",
            priority="p2",
            labels=("type:docs", "size:small", "risk:privacy"),
            milestone="Learning Log Reviewable Version",
            acceptance_checks=("Mentions local-only use.", "Mentions fictional data only."),
            privacy_note="Do not include private names, screenshots, or real account data.",
        ),
        PortfolioIssue(
            title="Plan next improvement issue",
            context="The project needs one follow-up idea without expanding the first version.",
            outcome="Record a small future issue for CSV export.",
            column="Backlog",
            priority="p3",
            labels=("type:feature", "size:medium"),
            milestone="Future Improvements",
            acceptance_checks=("Issue names one output.", "Issue states it is not part of version one."),
            privacy_note="Use fictional file names only.",
        ),
    )


def combined_issue_text(issue: PortfolioIssue) -> str:
    values = (
        issue.title,
        issue.context,
        issue.outcome,
        issue.column,
        issue.priority,
        *issue.labels,
        issue.milestone,
        *issue.acceptance_checks,
        issue.privacy_note,
        issue.evidence_note,
    )
    return " ".join(values).lower()


def has_label_prefix(issue: PortfolioIssue, prefix: str) -> bool:
    return any(label.startswith(prefix) for label in issue.labels)


def review_issue(issue: PortfolioIssue) -> tuple[str, ...]:
    blockers: list[str] = []
    if len(issue.title.split()) < 3:
        blockers.append(f"{issue.title}: title is too vague")
    if not issue.context.strip():
        blockers.append(f"{issue.title}: missing context")
    if not issue.outcome.strip():
        blockers.append(f"{issue.title}: missing outcome")
    if issue.column not in VALID_COLUMNS:
        blockers.append(f"{issue.title}: invalid column")
    if issue.priority not in ALLOWED_PRIORITIES:
        blockers.append(f"{issue.title}: invalid priority")
    if not has_label_prefix(issue, "type:"):
        blockers.append(f"{issue.title}: missing type label")
    if not has_label_prefix(issue, "size:"):
        blockers.append(f"{issue.title}: missing size label")
    if not issue.milestone.strip():
        blockers.append(f"{issue.title}: missing milestone")
    if len(issue.acceptance_checks) < 2:
        blockers.append(f"{issue.title}: needs at least two acceptance checks")
    if "fictional" not in issue.privacy_note.lower() and "private" not in issue.privacy_note.lower():
        blockers.append(f"{issue.title}: privacy note is too weak")
    if issue.column == "Done" and not issue.evidence_note.strip():
        blockers.append(f"{issue.title}: done issue lacks evidence note")
    text = combined_issue_text(issue)
    for term in BLOCKED_TERMS:
        if term in text:
            blockers.append(f"{issue.title}: blocked marker found: {term}")
    return tuple(blockers)


def count_by_milestone(issues: tuple[PortfolioIssue, ...]) -> dict[str, int]:
    counts: dict[str, int] = defaultdict(int)
    for issue in issues:
        counts[issue.milestone or "Unassigned"] += 1
    return dict(counts)


def review_board(issues: tuple[PortfolioIssue, ...]) -> BoardReview:
    blockers: list[str] = []
    warnings: list[str] = []
    column_counts = Counter(issue.column for issue in issues)
    for issue in issues:
        blockers.extend(review_issue(issue))
    if not issues:
        blockers.append("Board has no issues.")
    if column_counts["In Progress"] > MAX_IN_PROGRESS:
        blockers.append("Too many issues are in progress.")
    if column_counts["Review"] == 0:
        warnings.append("No issue is waiting for review.")
    if column_counts["Done"] == 0:
        warnings.append("No completed evidence exists yet.")
    return BoardReview(
        blockers=tuple(blockers),
        warnings=tuple(warnings),
        column_counts=dict(column_counts),
        milestone_counts=count_by_milestone(issues),
    )


def bullet_list(items: tuple[str, ...] | list[str]) -> str:
    if not items:
        return "- None\n"
    return "".join(f"- {item}\n" for item in items)


def format_board_summary(issues: tuple[PortfolioIssue, ...], review: BoardReview) -> str:
    lines = [
        "# Managed Project Board Summary",
        "",
        "## Board Columns",
        "",
    ]
    for column in VALID_COLUMNS:
        lines.append(f"- {column}: {review.column_counts.get(column, 0)}")
    lines.extend(["", "## Milestones", ""])
    for milestone, count in sorted(review.milestone_counts.items()):
        lines.append(f"- {milestone}: {count} issue(s)")
    lines.extend(["", "## Issues", ""])
    for issue in issues:
        lines.extend(
            [
                f"### {issue.title}",
                "",
                f"- Column: {issue.column}",
                f"- Priority: {issue.priority}",
                f"- Milestone: {issue.milestone}",
                f"- Outcome: {issue.outcome}",
                "- Acceptance checks:",
                bullet_list(issue.acceptance_checks),
                f"- Privacy note: {issue.privacy_note}",
                f"- Evidence note: {issue.evidence_note or 'Not complete yet.'}",
                "",
            ]
        )
    lines.extend(
        [
            "## Review Blockers",
            "",
            bullet_list(list(review.blockers)),
            "## Review Warnings",
            "",
            bullet_list(list(review.warnings)),
        ]
    )
    return "\n".join(lines)


def write_outputs(output_dir: Path, issues: tuple[PortfolioIssue, ...], review: BoardReview) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = format_board_summary(issues, review)
    (output_dir / "project-board-summary.md").write_text(summary, encoding="utf-8")
    report = {
        "ready_for_human_review": review.ready_for_human_review,
        "blockers": list(review.blockers),
        "warnings": list(review.warnings),
        "column_counts": review.column_counts,
        "milestone_counts": review.milestone_counts,
        "published": False,
    }
    (output_dir / "project-board-review.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


class ManagedBoardTests(unittest.TestCase):
    def test_demo_board_is_ready_for_human_review(self) -> None:
        review = review_board(demo_issues())
        self.assertTrue(review.ready_for_human_review)

    def test_missing_milestone_blocks_review(self) -> None:
        issue = demo_issues()[0]
        broken = PortfolioIssue(
            title=issue.title,
            context=issue.context,
            outcome=issue.outcome,
            column=issue.column,
            priority=issue.priority,
            labels=issue.labels,
            milestone="",
            acceptance_checks=issue.acceptance_checks,
            privacy_note=issue.privacy_note,
            evidence_note=issue.evidence_note,
        )
        review = review_board((broken,))
        self.assertIn(f"{issue.title}: missing milestone", review.blockers)

    def test_private_marker_blocks_review(self) -> None:
        issue = demo_issues()[1]
        risky = PortfolioIssue(
            title=issue.title,
            context="Store a token in the issue for later.",
            outcome=issue.outcome,
            column=issue.column,
            priority=issue.priority,
            labels=issue.labels,
            milestone=issue.milestone,
            acceptance_checks=issue.acceptance_checks,
            privacy_note=issue.privacy_note,
            evidence_note=issue.evidence_note,
        )
        review = review_board((risky,))
        self.assertIn(f"{issue.title}: blocked marker found: token", review.blockers)

    def test_done_issue_without_evidence_blocks_review(self) -> None:
        issue = demo_issues()[0]
        broken = PortfolioIssue(
            title=issue.title,
            context=issue.context,
            outcome=issue.outcome,
            column="Done",
            priority=issue.priority,
            labels=issue.labels,
            milestone=issue.milestone,
            acceptance_checks=issue.acceptance_checks,
            privacy_note=issue.privacy_note,
            evidence_note="",
        )
        review = review_board((broken,))
        self.assertIn(f"{issue.title}: done issue lacks evidence note", review.blockers)

    def test_too_many_in_progress_blocks_review(self) -> None:
        issues = tuple(
            PortfolioIssue(
                title=f"Review task {number}",
                context="Fictional project task for board limit testing.",
                outcome="Keep the task visible while work is active.",
                column="In Progress",
                priority="p2",
                labels=("type:docs", "size:small"),
                milestone="Learning Log Reviewable Version",
                acceptance_checks=("Task has a clear outcome.", "Task has review criteria."),
                privacy_note="Use fictional project details only.",
            )
            for number in range(3)
        )
        review = review_board(issues)
        self.assertIn("Too many issues are in progress.", review.blockers)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local managed project board pack.")
    parser.add_argument("--output", default="generated/month04-career-project-board")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(ManagedBoardTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    issues = demo_issues()
    review = review_board(issues)
    write_outputs(Path(args.output), issues, review)
    print(f"Board ready for human review: {review.ready_for_human_review}")
    return 0 if review.ready_for_human_review else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The normal run writes a readable Markdown board summary and JSON report. The test run proves the planner catches missing milestones, private markers, done-without-evidence claims, and too much active work.

## ⚠️ Common Mistakes

- Treating the generated board pack as a live GitHub project.
- Publishing issue examples that include secrets, account details, real client names, or local private paths.
- Moving too many tasks into progress at once.
- Marking issues as done without evidence notes.
- Claiming that a clean planning report proves job readiness.

## 💡 Reminder

The capstone prepares board evidence for human review. It does not create a live board, publish issues, or approve the project.

## 🧼 Clean-Code Lens

- Keep issue data, issue review, board review, formatting, output writing, CLI handling, and tests separate.
- Use constants for allowed states and blocked markers.
- Keep generated output inside a predictable local folder.
- Test risky cases as carefully as clean cases.
- Make `published: False` explicit in local review output.

## 🧪 Practice Tasks

1. Add an `owner` field and keep it fictional.
2. Add a warning when a milestone has more than five issues.
3. Add a test for an issue missing a `type:` label.
4. Add a `Blocked` column and require a blocker explanation.
5. Write three sentences explaining how this board would support a portfolio case study.

## ✅ Knowledge Check

1. What files does this capstone generate?
2. Why does it block private markers?
3. Why does it limit in-progress work?
4. What does `published: False` communicate?
5. What does test mode prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: Markdown summary, JSON report, local generated folder
END

QUESTION 2
BEGIN
  CONSIDER: public issue risk, secrets, private personal data
END

QUESTION 3
BEGIN
  CONSIDER: focus, finish work, reveal overload
END

QUESTION 4
BEGIN
  CONSIDER: local draft, no live board, no public approval
END

QUESTION 5
BEGIN
  CONSIDER: clean board, missing milestone, private marker, done evidence, overload
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: About issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues)
- [GitHub Docs: About milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)
- [GitHub Docs: About Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)

## 🧭 Takeaways

- Managed board evidence is part of professional portfolio storytelling.
- Useful issue cards need context, outcomes, milestones, acceptance checks, and privacy boundaries.
- Tests make planning automation more trustworthy without turning it into final approval.
- A local board pack prepares human review; it does not replace public tool setup or real project judgment.


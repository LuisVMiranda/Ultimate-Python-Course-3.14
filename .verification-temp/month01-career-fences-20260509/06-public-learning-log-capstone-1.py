from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import unittest


REQUIRED_FIELDS = ("date", "topic", "evidence", "next_action")
PRIVATE_MARKERS = ("secret", "password", "token", "customer:", "home address", ".env")
INFLATED_CLAIMS = ("mastered", "expert", "production ready", "guaranteed")


@dataclass(frozen=True)
class LearningEntry:
    date: str
    topic: str
    evidence: str
    next_action: str


@dataclass(frozen=True)
class LearningLogReport:
    entries_reviewed: int
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def public_log_ready(self) -> bool:
        return not self.blockers


def demo_entries() -> list[LearningEntry]:
    return [
        LearningEntry(
            date="2026-05-09",
            topic="Git staging",
            evidence="Practiced reading git status before staging README changes",
            next_action="Write smaller commits for each learning-log improvement",
        ),
        LearningEntry(
            date="2026-05-10",
            topic="Portfolio privacy",
            evidence="Created a .gitignore checklist for generated and private files",
            next_action="Review sample data before making the repository public",
        ),
    ]


def entry_text(entry: LearningEntry) -> str:
    return " ".join((entry.date, entry.topic, entry.evidence, entry.next_action)).lower()


def validate_entry(entry: LearningEntry, index: int) -> list[str]:
    blockers: list[str] = []
    values = {
        "date": entry.date,
        "topic": entry.topic,
        "evidence": entry.evidence,
        "next_action": entry.next_action,
    }
    for field in REQUIRED_FIELDS:
        if not values[field].strip():
            blockers.append(f"entry {index}: missing {field}")
    lowered = entry_text(entry)
    for marker in PRIVATE_MARKERS:
        if marker in lowered:
            blockers.append(f"entry {index}: private marker found: {marker}")
    for claim in INFLATED_CLAIMS:
        if claim in lowered:
            blockers.append(f"entry {index}: inflated claim found: {claim}")
    return blockers


def review_entries(entries: list[LearningEntry]) -> LearningLogReport:
    blockers: list[str] = []
    warnings: list[str] = []
    if not entries:
        blockers.append("no learning entries provided")
    for index, entry in enumerate(entries, start=1):
        blockers.extend(validate_entry(entry, index))
        if len(entry.evidence.split()) < 5:
            warnings.append(f"entry {index}: evidence may be too thin")
    return LearningLogReport(
        entries_reviewed=len(entries),
        blockers=tuple(blockers),
        warnings=tuple(warnings),
    )


def format_markdown(entries: list[LearningEntry], report: LearningLogReport) -> str:
    if not report.public_log_ready:
        raise ValueError("Cannot format a public log with blockers")
    lines = [
        "# Public Learning Log",
        "",
        "This log uses fictional training entries and avoids private data.",
        "",
        "| Date | Topic | Evidence | Next Action |",
        "|---|---|---|---|",
    ]
    for entry in entries:
        lines.append(
            f"| {entry.date} | {entry.topic} | {entry.evidence} | {entry.next_action} |"
        )
    lines.extend(
        [
            "",
            "## Review Notes",
            "",
            "- This log is learning evidence, not proof of production readiness.",
            "- Entries should be reviewed before committing to public history.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_outputs(output_dir: Path, entries: list[LearningEntry], report: LearningLogReport) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    report_payload = {
        "entries_reviewed": report.entries_reviewed,
        "blockers": list(report.blockers),
        "warnings": list(report.warnings),
        "public_log_ready": report.public_log_ready,
        "published": False,
    }
    (output_dir / "learning-log-report.json").write_text(
        json.dumps(report_payload, indent=2),
        encoding="utf-8",
    )
    if report.public_log_ready:
        (output_dir / "PUBLIC_LEARNING_LOG.md").write_text(
            format_markdown(entries, report),
            encoding="utf-8",
        )


class PublicLearningLogTests(unittest.TestCase):
    def test_clean_entries_are_ready(self) -> None:
        report = review_entries(demo_entries())
        self.assertTrue(report.public_log_ready)

    def test_missing_topic_blocks_log(self) -> None:
        entries = [LearningEntry("2026-05-09", "", "Built a Git checklist", "Review status")]
        report = review_entries(entries)
        self.assertTrue(any("missing topic" in blocker for blocker in report.blockers))

    def test_private_marker_blocks_log(self) -> None:
        entries = [LearningEntry("2026-05-09", "Secrets", "Removed password from .env", "Rotate token")]
        report = review_entries(entries)
        self.assertFalse(report.public_log_ready)

    def test_inflated_claim_blocks_log(self) -> None:
        entries = [LearningEntry("2026-05-09", "Git", "Mastered production ready Git", "Apply for jobs")]
        report = review_entries(entries)
        self.assertTrue(any("inflated claim" in blocker for blocker in report.blockers))

    def test_markdown_contains_boundary_note(self) -> None:
        entries = demo_entries()
        report = review_entries(entries)
        markdown = format_markdown(entries, report)
        self.assertIn("not proof of production readiness", markdown)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a safe public learning log from fictional entries.")
    parser.add_argument("--output", default="generated/month01-career-public-learning-log")
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()

    if args.test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(PublicLearningLogTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1

    entries = demo_entries()
    report = review_entries(entries)
    write_outputs(Path(args.output), entries, report)
    print(f"Reviewed {report.entries_reviewed} entries.")
    return 0 if report.public_log_ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
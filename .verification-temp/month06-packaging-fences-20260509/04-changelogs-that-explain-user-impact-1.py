from dataclasses import dataclass
from pathlib import Path
import re


HEADING_PATTERN = re.compile(r"^## \[(?P<version>[^\]]+)\](?: - (?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2}))?$")


@dataclass(frozen=True)
class ChangelogSection:
    version: str
    date: str | None
    bullets: tuple[str, ...]


def parse_changelog_sections(text: str) -> list[ChangelogSection]:
    sections: list[ChangelogSection] = []
    current_version: str | None = None
    current_date: str | None = None
    bullets: list[str] = []

    for line in text.splitlines():
        heading = HEADING_PATTERN.match(line)
        if heading:
            if current_version is not None:
                sections.append(ChangelogSection(current_version, current_date, tuple(bullets)))
            current_version = heading.group("version")
            current_date = heading.group("date")
            bullets = []
            continue

        if current_version is not None and line.startswith("- "):
            bullets.append(line[2:].strip())

    if current_version is not None:
        sections.append(ChangelogSection(current_version, current_date, tuple(bullets)))

    return sections


def review_changelog(path: Path, expected_version: str) -> list[str]:
    sections = parse_changelog_sections(path.read_text(encoding="utf-8"))
    matching = [section for section in sections if section.version == expected_version]

    if not matching:
        return [f"Missing changelog section for {expected_version}"]

    section = matching[0]
    issues: list[str] = []
    if not section.date:
        issues.append("Release section should include an ISO date")
    if not section.bullets:
        issues.append("Release section should include at least one bullet")
    if any(len(bullet.split()) < 4 for bullet in section.bullets):
        issues.append("Changelog bullets should describe user impact")
    return issues


if __name__ == "__main__":
    path = Path("generated/month06-changelog-demo/CHANGELOG.md")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Changelog\n\n"
        "## [0.6.0] - 2026-05-09\n"
        "- Added validation that explains malformed CSV rows before import.\n",
        encoding="utf-8",
    )
    print(review_changelog(path, "0.6.0"))
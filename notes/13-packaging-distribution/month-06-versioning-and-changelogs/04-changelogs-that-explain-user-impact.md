# Changelogs That Explain User Impact

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a changelog is for.
- Write entries that describe user-visible impact.
- Separate changelog entries from commit messages.
- Parse a simple `CHANGELOG.md` to verify a release section exists.

## 🧠 Layman Explanation

A changelog is the release history written for humans. It tells users and teammates what changed, why it matters, and whether they need to do anything. A commit log records development steps; a changelog explains release impact.

> Key mental model: a changelog translates developer work into release meaning.

Good changelog entries are specific. "Fixed bug" is weak. "Fixed CSV import rejecting lowercase headers" is useful because it names the user-visible behavior.

## 🌍 Why This Matters

Professional teams use changelogs for support, onboarding, compliance reviews, customer communication, and release approval. A clear changelog helps a teammate decide whether a new version is safe to upgrade to and helps a future maintainer understand why the release happened.

Changelogs should not contain secrets, private customer names, internal ticket URLs that outsiders cannot access, or vague development noise.

## 📚 Concept Walkthrough

| Changelog Part | Purpose | Better Than |
|---|---|---|
| Version heading | Identifies the release | "Latest changes" |
| Date | Shows when release happened | Guessing from file history |
| Category | Groups impact | One unstructured paragraph |
| Specific entry | Explains behavior change | "Minor fixes" |
| Upgrade note | Warns about action needed | Surprise breakage |

## 💻 Code Example

This example checks whether a changelog has a section for a planned version and whether the section has at least one meaningful bullet.

```python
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
```

The parser is intentionally simple. Real changelogs may include links, categories, and multiple paragraphs. The habit is to require a clear release section before calling a release ready.

## ⚠️ Common Mistakes

- Copying raw commit messages into the changelog.
- Writing bullets so vague that users cannot tell what changed.
- Forgetting a release date.
- Mentioning private customer names, secret URLs, or internal-only incident details.
- Updating a changelog for a version that does not match package metadata.

## 💡 Reminder

A changelog entry should answer: what changed, who notices, and what action might be needed?

## 🧼 Clean-Code Lens

- Parse headings and bullets with small functions.
- Treat changelog text as user-facing documentation.
- Return all review issues instead of stopping early.
- Keep release dates in an easy-to-read ISO format.
- Scan changelog content for private markers before sharing publicly.

## 🧪 Practice Tasks

1. Add a second bullet under `0.6.0` and verify the parser captures it.
2. Create a changelog section without a date and predict the issue.
3. Rewrite the weak bullet "Fixed stuff" into a user-impact bullet.
4. Add a check for forbidden words such as `token` or `private`.

## ✅ Knowledge Check

1. What is the main purpose of a changelog?
2. How is a changelog different from a commit log?
3. Why should a release section include a date?
4. What makes a changelog bullet useful?
5. What information should not appear in a public changelog?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: human release history, user impact, support evidence
END

QUESTION 2
BEGIN
  CONSIDER: development steps versus release meaning
END

QUESTION 3
BEGIN
  CONSIDER: traceability, support, timeline
END

QUESTION 4
BEGIN
  CONSIDER: specific behavior, affected user, action needed
END

QUESTION 5
BEGIN
  CONSIDER: secrets, customer names, private URLs, internal-only details
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Python Packaging User Guide: Project metadata](https://packaging.python.org/en/latest/specifications/pyproject-toml/#declaring-project-metadata-the-project-table)
- [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)

## 🧭 Takeaways

- Changelogs explain releases for humans.
- Good entries describe user-visible impact, not vague development activity.
- Changelog sections should agree with package versions before release.


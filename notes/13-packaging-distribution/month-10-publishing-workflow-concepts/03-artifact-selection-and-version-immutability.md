# Artifact Selection And Version Immutability

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a release should choose artifacts deliberately.
- Check whether wheel and source distribution filenames agree on a version.
- Explain why a public version should be treated as immutable.
- Create a local artifact/version report without building or uploading packages.

## 🧠 Layman Explanation

A release artifact is the package file users receive. Version immutability means that once version `1.2.0` is released publicly, the team should not quietly replace it with different contents. If something is wrong, the professional move is to publish a new version, not rewrite history.

> Key mental model: a version number is a public promise attached to specific release files.

This lesson inspects fictional filenames. It does not build wheels, inspect real archives, upload packages, or contact package indexes.

## 🌍 Why This Matters

Users, dependency lock files, build systems, vulnerability scanners, and incident reports all depend on stable version meaning. If the same version can point to different contents over time, teams cannot reproduce installs or investigate production behavior reliably.

Artifact selection also matters because users may need both a wheel and a source distribution. A dry-run checklist should record which files are planned for release and whether they match the intended version.

## 📚 Concept Walkthrough

| Artifact Question | Why It Matters | Good Evidence |
|---|---|---|
| Which files are planned? | Prevents missing or extra uploads | Explicit artifact list |
| Do versions match? | Prevents mixed release sets | Same project version in filenames |
| Was this version used before? | Protects immutability | Release history check |
| Are artifact types expected? | Supports installers and downstream users | Wheel and source distribution planned |
| Is selection approved? | Prevents accidental upload | Reviewer gate recorded |

## 💻 Code Example

Run this script from a practice folder. It writes a fictional artifact/version report under `generated/month10-artifact-selection/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import re


ARTIFACT_PATTERN = re.compile(
    r"^(?P<name>[A-Za-z0-9_.-]+)-(?P<version>[0-9][A-Za-z0-9_.!+]*)"
)


@dataclass(frozen=True)
class ArtifactPlan:
    project_name: str
    intended_version: str
    files: tuple[str, ...]
    previously_released_versions: tuple[str, ...]
    reviewer: str


PLAN = ArtifactPlan(
    project_name="ledger-tools",
    intended_version="1.4.0",
    files=(
        "ledger_tools-1.4.0-py3-none-any.whl",
        "ledger_tools-1.4.0.tar.gz",
    ),
    previously_released_versions=("1.2.0", "1.3.0"),
    reviewer="release-owner",
)


def normalize_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def artifact_kind(filename: str) -> str:
    if filename.endswith(".whl"):
        return "wheel"
    if filename.endswith(".tar.gz"):
        return "source-distribution"
    return "unknown"


def parse_artifact_version(filename: str) -> str:
    if filename.endswith(".whl"):
        parts = filename.split("-")
        return parts[1] if len(parts) >= 2 else ""
    if filename.endswith(".tar.gz"):
        stem = filename.removesuffix(".tar.gz")
        parts = stem.rsplit("-", 1)
        return parts[1] if len(parts) == 2 else ""
    match = ARTIFACT_PATTERN.match(filename)
    return match.group("version") if match else ""


def review_artifacts(plan: ArtifactPlan) -> dict[str, object]:
    issues: list[str] = []
    kinds = {artifact_kind(filename) for filename in plan.files}
    versions = {parse_artifact_version(filename) for filename in plan.files}

    if "wheel" not in kinds:
        issues.append("Wheel artifact is missing")
    if "source-distribution" not in kinds:
        issues.append("Source distribution artifact is missing")
    if "" in versions:
        issues.append("At least one artifact filename did not expose a version")
    if versions != {plan.intended_version}:
        issues.append("Artifact versions do not all match the intended version")
    if plan.intended_version in plan.previously_released_versions:
        issues.append("Intended version already appears in release history")
    if not plan.reviewer.strip():
        issues.append("Release reviewer is missing")

    return {
        "project": normalize_name(plan.project_name),
        "intended_version": plan.intended_version,
        "artifact_files": list(plan.files),
        "artifact_kinds": sorted(kinds),
        "detected_versions": sorted(versions),
        "previously_released_versions": list(plan.previously_released_versions),
        "reviewer": plan.reviewer,
        "issues": issues,
        "ready_for_upload_review": not issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local artifact/version report.")
    parser.add_argument("--output", default="generated/month10-artifact-selection/report.json")
    args = parser.parse_args()

    report = review_artifacts(PLAN)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if report["ready_for_upload_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

This example uses filename checks only. A real release also needs artifact inspection, hash recording, clean build evidence, clean install testing, vulnerability review, and approval before upload.

## ⚠️ Common Mistakes

- Rebuilding the same public version after discovering a mistake.
- Uploading only the file that happened to be easiest to create.
- Mixing artifact files from different versions in one release.
- Forgetting to check whether the version has already been published.
- Treating filename review as equivalent to archive-content inspection.

## 💡 Reminder

If a public release is wrong, fix forward with a new version instead of pretending the same version means something new.

## 🧼 Clean-Code Lens

- Keep artifact parsing separate from release decision logic.
- Normalize project names for comparison, but preserve original filenames in reports.
- Store release history as explicit data.
- Return structured issues instead of a single vague failure.
- Avoid upload logic inside artifact-review tools.

## 🧪 Practice Tasks

1. Change one file to version `1.4.1` and predict the issue.
2. Remove the source distribution and explain the report.
3. Add `1.4.0` to the release history and describe the immutability risk.
4. Add an unknown artifact type such as `.zip`.
5. Write three checks that would happen after this filename review.

## ✅ Knowledge Check

1. What does version immutability mean?
2. Why should wheel and source distribution versions match?
3. Why does the script check release history?
4. What release evidence is still missing after this script passes?
5. Why should the report preserve original artifact filenames?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: public promise, same version, same release meaning
END

QUESTION 2
BEGIN
  CONSIDER: one release set, installer clarity, user trust
END

QUESTION 3
BEGIN
  CONSIDER: duplicate version, overwrite risk, fix forward
END

QUESTION 4
BEGIN
  CONSIDER: content inspection, hashes, clean install, approval
END

QUESTION 5
BEGIN
  CONSIDER: audit evidence, reviewer visibility, exact file names
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
- [Python Packaging User Guide: Binary distribution format](https://packaging.python.org/en/latest/specifications/binary-distribution-format/)
- [Python Packaging User Guide: Source distribution format](https://packaging.python.org/en/latest/specifications/source-distribution-format/)
- [Python Packaging User Guide: Version specifiers](https://packaging.python.org/en/latest/specifications/version-specifiers/)

## 🧭 Takeaways

- Artifact selection is a release decision, not a leftover build-folder cleanup task.
- Public versions should be treated as immutable.
- Filename review is useful but must be followed by deeper artifact and publish gates.

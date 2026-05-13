# Version Artifact Alignment Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why artifact filenames must align with package metadata.
- Extract expected version signals from simple wheel and sdist names.
- Compare artifact versions with a planned release version.
- Build a local checklist for versioned release evidence.

## 🧠 Layman Explanation

If the box says `0.6.0`, the receipt says `0.7.0`, and the manual says `0.5.0`, nobody knows which product they have. Package artifacts need the same discipline. The file name, metadata, changelog, and release report should all point to the same version.

> Key mental model: a release is ready only when all version evidence tells the same story.

This lesson focuses on artifact-name checks. It does not build artifacts and does not upload anything.

## 🌍 Why This Matters

Version mismatch can turn a small release into a support problem. Users may install one artifact while reading release notes for another. Dependency constraints may select a version that does not contain the expected fix. A local alignment check catches these problems before a package index makes them public.

## 📚 Concept Walkthrough

| Evidence | Example | Alignment Question |
|---|---|---|
| Planned version | `0.6.0` | What are we trying to release? |
| Wheel filename | `ledger_tools-0.6.0-py3-none-any.whl` | Does the wheel name include the planned version? |
| Sdist filename | `ledger_tools-0.6.0.tar.gz` | Does the sdist name include the planned version? |
| Metadata version | `Version: 0.6.0` | Does built metadata match? |
| Changelog heading | `## [0.6.0]` | Did humans document this version? |

## 💻 Code Example

This example checks a planned version against simplified wheel and sdist artifact filenames.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ArtifactVersionEvidence:
    planned_version: str
    wheel_versions: tuple[str, ...]
    sdist_versions: tuple[str, ...]
    issues: tuple[str, ...]


def wheel_version_from_name(path: Path) -> str | None:
    parts = path.name.split("-")
    if len(parts) < 2 or not path.name.endswith(".whl"):
        return None
    return parts[1]


def sdist_version_from_name(path: Path, distribution_name: str) -> str | None:
    prefix = distribution_name.replace("-", "_") + "-"
    suffix = ".tar.gz"
    if not path.name.startswith(prefix) or not path.name.endswith(suffix):
        return None
    return path.name[len(prefix) : -len(suffix)]


def review_artifact_versions(
    artifacts: list[Path],
    distribution_name: str,
    planned_version: str,
) -> ArtifactVersionEvidence:
    wheel_versions: list[str] = []
    sdist_versions: list[str] = []
    issues: list[str] = []

    for artifact in artifacts:
        if artifact.name.endswith(".whl"):
            version = wheel_version_from_name(artifact)
            if version:
                wheel_versions.append(version)
        elif artifact.name.endswith(".tar.gz"):
            version = sdist_version_from_name(artifact, distribution_name)
            if version:
                sdist_versions.append(version)

    if len(wheel_versions) != 1:
        issues.append("Expected exactly one wheel version")
    if len(sdist_versions) != 1:
        issues.append("Expected exactly one sdist version")

    all_versions = wheel_versions + sdist_versions
    if any(version != planned_version for version in all_versions):
        issues.append("Artifact version does not match planned version")

    return ArtifactVersionEvidence(
        planned_version=planned_version,
        wheel_versions=tuple(wheel_versions),
        sdist_versions=tuple(sdist_versions),
        issues=tuple(issues),
    )


if __name__ == "__main__":
    artifacts = [
        Path("dist/ledger_tools-0.6.0-py3-none-any.whl"),
        Path("dist/ledger_tools-0.6.0.tar.gz"),
    ]
    print(review_artifact_versions(artifacts, "ledger-tools", "0.6.0"))
```

Real package filenames have formal rules, and wheel names contain more than the version. This beginner check teaches the evidence habit before deeper packaging-tool checks.

## ⚠️ Common Mistakes

- Reviewing only the wheel and forgetting the sdist.
- Assuming artifact filenames are correct because the build command finished.
- Comparing artifact versions with a hard-coded old release.
- Ignoring duplicate artifacts in `dist/`.
- Publishing when the changelog and artifact names disagree.

## 💡 Reminder

Clean `dist/` folders and explicit planned versions make release review easier.

## 🧼 Clean-Code Lens

- Keep filename parsing small and testable.
- Return structured evidence for review reports.
- Detect missing, duplicate, and mismatched artifacts separately.
- Avoid installing artifacts just to inspect names.
- Keep local release checks free of credentials and package-index access.

## 🧪 Practice Tasks

1. Add a stale wheel named `ledger_tools-0.5.0-py3-none-any.whl` and predict the issue.
2. Add a check that rejects more than two files in `dist/`.
3. Extend the evidence dataclass with `artifact_count`.
4. Write a release checklist item for cleaning old artifacts before building.

## ✅ Knowledge Check

1. Why should wheel and sdist versions match?
2. What can happen if stale artifacts remain in `dist/`?
3. Why is artifact-name review not the same as install testing?
4. What is the planned version used for?
5. Why should publishing stop when version evidence disagrees?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: same release, same promise, traceability
END

QUESTION 2
BEGIN
  CONSIDER: accidental upload, wrong install, support confusion
END

QUESTION 3
BEGIN
  CONSIDER: filename evidence, installed behavior, separate gate
END

QUESTION 4
BEGIN
  CONSIDER: target release label, comparison anchor, checklist input
END

QUESTION 5
BEGIN
  CONSIDER: user trust, package index permanence, release rollback cost
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Binary distribution format](https://packaging.python.org/specifications/binary-distribution-format/)
- [Python Packaging User Guide: Source distribution format](https://packaging.python.org/specifications/source-distribution-format/)

## 🧭 Takeaways

- Artifact filenames are release evidence.
- Version alignment checks should catch missing, duplicate, and stale outputs.
- Artifact-name checks are useful, but they do not replace metadata inspection or install testing.


# Versioning Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain package versions in everyday language.
- Distinguish project versions from Git commits and release notes.
- Recognize beginner-friendly version labels that follow Python packaging expectations.
- Build a small local version-label reviewer.

## 🧠 Layman Explanation

A package version is like the label on a shipped product box. It tells users, teammates, installers, and support staff which exact release they are talking about. If two boxes have the same label but different contents, trust breaks quickly.

> Key mental model: a version is a public promise that this set of files can be identified again later.

Versions are not just marketing names. Packaging tools use them to decide upgrade order, dependency compatibility, and whether an artifact is newer than another artifact.

## 🌍 Why This Matters

In real teams, a bug report often starts with "which version are you using?" A good answer helps developers reproduce behavior, inspect the right artifact, and decide whether a fix already exists. A vague answer like "latest" is not enough because "latest" changes over time.

Python packaging uses a formal version scheme described by PyPA and PEP 440. You do not need to memorize every edge case yet, but you should learn the common shape: final releases like `1.4.0`, pre-releases like `1.5.0rc1`, post releases like `1.4.0.post1`, and development releases like `1.5.0.dev2`.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Project version | The release label declared by the project | `version = "0.6.0"` in metadata |
| Artifact version | The version embedded in a built filename or metadata | `ledger_tools-0.6.0-py3-none-any.whl` |
| Release note | Human explanation of what changed | "Added CSV import validation" |
| Git tag | Repository marker that may point at release source | `v0.6.0` |
| Dependency specifier | Rule about acceptable versions | `ledger-tools>=0.6,<0.7` |

## 💻 Code Example

This example checks whether a version label is simple enough for a beginner package release. It does not replace a full packaging tool. It helps you catch obvious mistakes before deeper tooling runs.

```python
from dataclasses import dataclass
import re


VERSION_PATTERN = re.compile(
    r"^(?P<release>[0-9]+(?:\.[0-9]+)*)"
    r"(?:(?P<pre>a|b|rc)(?P<pre_number>[0-9]+))?"
    r"(?:(?P<post>\.post[0-9]+))?"
    r"(?:(?P<dev>\.dev[0-9]+))?$"
)


@dataclass(frozen=True)
class VersionReview:
    label: str
    is_valid: bool
    kind: str
    issues: tuple[str, ...]


def review_version_label(label: str) -> VersionReview:
    issues: list[str] = []

    if label != label.strip():
        issues.append("Version must not have leading or trailing spaces")

    if label.lower().startswith("v"):
        issues.append("Project metadata version should not start with v")

    match = VERSION_PATTERN.fullmatch(label.strip())
    if not match:
        issues.append("Version should look like 1.2.0, 1.2.0rc1, 1.2.0.post1, or 1.2.0.dev1")
        return VersionReview(label=label, is_valid=False, kind="unknown", issues=tuple(issues))

    kind = "final"
    if match.group("pre"):
        kind = "pre-release"
    if match.group("post"):
        kind = "post-release"
    if match.group("dev"):
        kind = "development"

    return VersionReview(label=label, is_valid=not issues, kind=kind, issues=tuple(issues))


if __name__ == "__main__":
    samples = ["0.6.0", "v0.6.0", "0.7.0rc1", "0.6.0.post1", " 0.6.0 "]
    for sample in samples:
        review = review_version_label(sample)
        print(f"{sample!r}: {review.kind}, valid={review.is_valid}, issues={list(review.issues)}")
```

The checker is intentionally conservative. Real packaging tools implement the full version specification. Your beginner habit is to keep common releases clear and reviewable.

## ⚠️ Common Mistakes

- Treating `v1.0.0` as the project metadata version instead of a possible Git tag name.
- Reusing the same version label after changing package behavior.
- Calling a release "latest" in documentation without recording the actual version.
- Inventing labels such as `spring-release` that packaging tools cannot compare.
- Assuming Git commits, artifacts, changelog entries, and package metadata automatically agree.

## 💡 Reminder

Use simple, boring version labels until you have a real reason to use pre-release, post-release, development, or local labels.

## 🧼 Clean-Code Lens

- Put version-review rules in a small function.
- Return structured data instead of printing directly inside validation logic.
- Keep beginner checks conservative and clearly documented.
- Avoid hidden network calls when reviewing local release metadata.
- Do not read credentials, package indexes, or private repository URLs as part of version checks.

## 🧪 Practice Tasks

1. Add a sample for `1.0.0.dev1` and predict its kind.
2. Add a rule that rejects uppercase letters in version labels.
3. Write a short explanation of why `v1.2.0` may be fine as a Git tag but not as the metadata version.
4. Create a release-support note that asks users for the exact package version.

## ✅ Knowledge Check

1. What does a package version identify?
2. Why is "latest" not enough for a support report?
3. What is the difference between a project metadata version and a Git tag?
4. Why should beginner projects prefer simple numeric versions?
5. What does the example checker intentionally not replace?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: release label, artifact identity, reproducible support
END

QUESTION 2
BEGIN
  CONSIDER: changes over time, cannot reproduce, exact evidence needed
END

QUESTION 3
BEGIN
  CONSIDER: metadata field, repository marker, possible v prefix
END

QUESTION 4
BEGIN
  CONSIDER: readability, tool comparison, fewer edge cases
END

QUESTION 5
BEGIN
  CONSIDER: full PEP 440 support, packaging tools, install behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Version specifiers](https://packaging.python.org/specifications/version-specifiers/)
- [PEP 440: Version Identification and Dependency Specification](https://peps.python.org/pep-0440/)

## 🧭 Takeaways

- A version is release evidence, not decoration.
- Python packaging versions follow a formal comparison scheme.
- Simple version labels make beginner releases easier to support and review.


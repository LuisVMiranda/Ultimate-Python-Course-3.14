# Packaging Portfolio Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a packaging portfolio proves in everyday language.
- Separate package evidence from release approval.
- Score a fictional package portfolio without building, installing, or publishing.
- Describe the remaining gates before a real package release.

## 🧠 Layman Explanation

A packaging portfolio is like a product sample table. You are not asking someone to trust a vague claim that "this package works." You are placing the important evidence in front of them: the project shape, the metadata, the command people run, the docs, the tests, the dependency notes, and the release review notes.

> Key mental model: a portfolio does not replace a release process; it makes the release conversation inspectable.

In this month, the portfolio stays local and fictional. It is meant to teach the thinking behind professional distribution without touching package indexes, credentials, private repositories, or real users.

## 🌍 Why This Matters

Hiring reviewers, teammates, and maintainers judge packaging work by evidence. A strong project says what it is, how to install it later, how to run it, what it tests, what it depends on, what artifacts were reviewed, and what still needs human approval.

Weak portfolios usually fail because they show only code. Professional portfolios show the package as a product: predictable structure, repeatable checks, clear limitations, and honest release boundaries.

## 📚 Concept Walkthrough

| Evidence Area | What It Shows | What It Does Not Prove |
|---|---|---|
| Layout | Source and test files are organized | The package was installed in a clean environment |
| Metadata | Name, version, Python requirement, and scripts are declared | The artifact was built correctly |
| Documentation | Users can understand the package | The docs cover every edge case |
| Tests | Important behavior is checked | There are no undiscovered bugs |
| Dependency review | Dependencies are intentional | Every dependency is risk-free |
| Artifact notes | Release files were reviewed | The package is published |
| Reproducibility notes | Build inputs are documented | Independent rebuilds passed |

## 💻 Code Example

The example below scores a fictional portfolio checklist. It does not inspect your real computer, upload anything, or call external services.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class PortfolioEvidence:
    layout_reviewed: bool
    metadata_reviewed: bool
    docs_reviewed: bool
    tests_reviewed: bool
    dependencies_reviewed: bool
    artifacts_reviewed: bool
    reproducibility_notes_present: bool
    release_owner_approval: bool


def classify_portfolio(evidence: PortfolioEvidence) -> str:
    required = (
        evidence.layout_reviewed,
        evidence.metadata_reviewed,
        evidence.docs_reviewed,
        evidence.tests_reviewed,
        evidence.dependencies_reviewed,
        evidence.artifacts_reviewed,
        evidence.reproducibility_notes_present,
    )
    if not all(required):
        return "portfolio evidence incomplete"
    if not evidence.release_owner_approval:
        return "release candidate evidence only"
    return "approved for a controlled release workflow"


demo = PortfolioEvidence(
    layout_reviewed=True,
    metadata_reviewed=True,
    docs_reviewed=True,
    tests_reviewed=True,
    dependencies_reviewed=True,
    artifacts_reviewed=True,
    reproducibility_notes_present=True,
    release_owner_approval=False,
)

print(classify_portfolio(demo))
```

The important detail is the middle result. Strong local evidence can still be "release candidate evidence only" because approval, clean install testing, independent rebuilds, and real publishing permissions are separate gates.

## ⚠️ Common Mistakes

- Calling a portfolio "published" when it has not been uploaded.
- Treating a passing script as release-owner approval.
- Showing only source code and no packaging evidence.
- Hiding missing tests behind polished documentation.
- Forgetting that dependencies and artifacts are part of the package story.

## 💡 Reminder

A packaging portfolio should be honest enough that a reviewer can trust the boundaries, not just the happy path.

## 🧼 Clean-Code Lens

- Represent evidence with named fields instead of loose strings.
- Keep scoring logic separate from printing or file writing.
- Make status labels conservative and specific.
- Store missing evidence as blockers, not vague notes.
- Avoid global mutable state in review tools.

## 🧪 Practice Tasks

1. Add a field for `security_reviewed` and decide whether it is required.
2. Add a field for `clean_install_tested` and classify it as a remaining gate.
3. Write three portfolio statuses that do not exaggerate readiness.
4. Explain why docs and tests should both be present.
5. Draft a one-paragraph portfolio note for a fictional CLI package.

## ✅ Knowledge Check

1. What does a packaging portfolio make easier for a reviewer?
2. Why is release-owner approval separate from local evidence?
3. Which evidence areas connect directly to user trust?
4. Why should missing evidence be recorded as a blocker?
5. What is dangerous about saying "published" too early?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: inspectable evidence, project shape, review conversation
END

QUESTION 2
BEGIN
  CONSIDER: human decision, permissions, real release workflow
END

QUESTION 3
BEGIN
  CONSIDER: docs, tests, dependencies, artifacts, metadata
END

QUESTION 4
BEGIN
  CONSIDER: conservative status, missing gate, reviewer trust
END

QUESTION 5
BEGIN
  CONSIDER: false claim, user impact, package index boundary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: The Python Standard Library](https://docs.python.org/3.14/library/index.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: PyPA specifications](https://packaging.python.org/en/latest/specifications/)

## 🧭 Takeaways

- A package portfolio is an evidence bundle, not a release button.
- Strong packaging evidence covers more than code.
- Honest status labels protect users, maintainers, and the learner's professional credibility.

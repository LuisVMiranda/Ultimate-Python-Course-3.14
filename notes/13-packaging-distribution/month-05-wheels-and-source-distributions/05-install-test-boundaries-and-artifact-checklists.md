# Install-Test Boundaries And Artifact Checklists

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between artifact inspection and install testing.
- Build a checklist that catches common release-artifact mistakes.
- Keep install-test instructions local and credential-free.
- Write deterministic checks for artifact review results.

## 🧠 Layman Explanation

Inspecting an artifact is like checking a sealed box label and contents list. Install testing is like opening a copy of the box in a clean room and proving the tool works there. Both matter, but they answer different questions.

> Key mental model: artifact inspection asks "what did we build?"; install testing asks "does it work after installation?"

This lesson stays on the inspection side and prepares the checklist that should happen before deeper install tests.

## 🌍 Why This Matters

Many packaging failures pass code tests because the source tree works locally. Then the release fails because the package did not include a required file, metadata was wrong, or the installer could not find the entry point. Artifact checks catch packaging mistakes that source-tree tests can miss.

## 📚 Concept Walkthrough

| Check | Question | Example Failure |
|---|---|---|
| Artifact pair | Do we have both wheel and sdist? | Only a wheel was built |
| Metadata | Do name and version match? | Wheel says `0.1.0`, sdist says `0.1.1` |
| Unsafe paths | Can members escape extraction? | `../secret.txt` in an archive |
| Forbidden names | Are private files present? | `.env` in sdist |
| Install boundary | Has a clean environment tested it? | Source tree imports work, installed package fails |

## 💻 Code Example

This example checks a simplified artifact review result. It focuses on checklist logic rather than creating real packages.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ArtifactChecklist:
    wheel_count: int
    sdist_count: int
    metadata_names: tuple[str, ...]
    metadata_versions: tuple[str, ...]
    unsafe_members: tuple[str, ...]
    forbidden_members: tuple[str, ...]
    install_test_recorded: bool


def review_checklist(checklist: ArtifactChecklist) -> list[str]:
    issues: list[str] = []

    if checklist.wheel_count != 1:
        issues.append("Expected exactly one pure-Python wheel for this beginner project")

    if checklist.sdist_count != 1:
        issues.append("Expected exactly one source distribution")

    if len(set(checklist.metadata_names)) != 1:
        issues.append("Artifact names do not agree")

    if len(set(checklist.metadata_versions)) != 1:
        issues.append("Artifact versions do not agree")

    if checklist.unsafe_members:
        issues.append("Unsafe archive member names found")

    if checklist.forbidden_members:
        issues.append("Private or forbidden files found")

    if not checklist.install_test_recorded:
        issues.append("Clean install-test evidence is missing")

    return issues


if __name__ == "__main__":
    demo = ArtifactChecklist(
        wheel_count=1,
        sdist_count=1,
        metadata_names=("ledger-tools", "ledger-tools"),
        metadata_versions=("0.1.0", "0.1.0"),
        unsafe_members=(),
        forbidden_members=(),
        install_test_recorded=False,
    )
    for issue in review_checklist(demo):
        print(issue)
```

A later workflow might record a clean install test with commands like these:

```text
python -m venv .venv-install-test
.venv-install-test\Scripts\python -m pip install --no-index --find-links dist ledger-tools
.venv-install-test\Scripts\python -c "import ledger_tools; print(ledger_tools.__version__)"
```

Those commands are intentionally shown as documentation, not executed by the lesson. They require careful local environment handling and are a separate verification layer.

## ⚠️ Common Mistakes

- Treating artifact inspection as a replacement for install testing.
- Running install tests inside the same environment that built the package.
- Forgetting to test the installed import package name.
- Uploading artifacts when metadata names or versions disagree.
- Letting private files pass because they do not break installation.

## 💡 Reminder

A green source-tree test suite is necessary, but it is not the same as proof that the packaged artifact installs correctly.

## 🧼 Clean-Code Lens

- Represent checklist input as structured data.
- Return issue lists instead of stopping at the first problem.
- Keep install-test evidence explicit.
- Avoid hidden network calls in package verification.
- Treat forbidden file checks as privacy and supply-chain controls.

## 🧪 Practice Tasks

1. Add a checklist field named `entry_point_tested`.
2. Create a checklist where wheel and sdist versions disagree, then predict the issues.
3. Write three rules for a clean install-test environment.
4. Explain why `--no-index --find-links dist` can be useful in local install testing.

## ✅ Knowledge Check

1. What does artifact inspection prove?
2. What does clean install testing prove?
3. Why should install tests run outside the source tree?
4. Why should metadata names and versions match across artifacts?
5. Why should private files be rejected even if the package installs?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: contents, metadata, unsafe paths, forbidden files
END

QUESTION 2
BEGIN
  CONSIDER: installed package, clean environment, import and CLI behavior
END

QUESTION 3
BEGIN
  CONSIDER: avoids source-tree import shadowing, realistic user environment
END

QUESTION 4
BEGIN
  CONSIDER: release traceability, support, same version promise
END

QUESTION 5
BEGIN
  CONSIDER: privacy leak, credentials, compliance, trust
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: The packaging flow](https://packaging.python.org/en/latest/flow/)
- [Python Packaging User Guide: Installing packages using pip and virtual environments](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)

## 🧭 Takeaways

- Artifact inspection and install testing are different quality gates.
- Release checklists should catch metadata, content, safety, and evidence gaps.
- Local install-test commands should avoid package indexes unless the workflow intentionally needs them.


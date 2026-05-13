# Packaged-Project Testing Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why packaged projects need more than ordinary code tests.
- Separate source-tree tests, installed-package tests, metadata checks, and CLI checks.
- Design a local package test plan that does not contact package indexes.
- Identify the release risks that a package test suite should make visible.

## 🧠 Layman Explanation

Testing a Python package is like testing both a recipe and the boxed product made from that recipe. Source-tree tests prove the code works while you are standing in the kitchen. Packaged-project tests ask whether the boxed product still contains the right pieces, imports correctly, exposes the promised command, and carries the right label.

> Key mental model: source tests ask "does the code work here?"; package tests ask "will the project work after it leaves this folder?"

A beginner often runs tests from the repository root and sees green output. That is useful, but it can hide packaging mistakes because Python can import files from the current directory even when the built or installed package would be missing something.

## 🌍 Why This Matters

Professional Python teams ship libraries, internal tools, CLIs, automation packages, and reusable service helpers. Users do not run those projects from the maintainer's source tree. They install a distribution package, import an import package, run an entry point, and expect metadata and documentation to match the release.

This month teaches the testing habits that sit between "my functions pass" and "this package is ready to release." It applies Packaging and Distribution review, Testing and Quality review, Cybersecurity review, and Proofreading review together.

## 📚 Concept Walkthrough

| Test Layer | Main Question | Example Failure |
|---|---|---|
| Source-tree tests | Does the code work during development? | A function returns the wrong total |
| Installed-package tests | Does the project work after installation? | `src/ledger_tools` was not included |
| Import-name checks | Can users import the documented package? | Distribution is `ledger-tools`, import is wrongly documented as `ledger-tools` |
| CLI checks | Does the entry-point callable behave? | `ledger-tools` points to a function that returns text instead of an exit code |
| Metadata checks | Does release evidence match the package? | `requires-python` is missing |
| Layout checks | Does the source structure protect tests? | Root imports hide missing package data |

The safest beginner workflow for this course is to model installed-package test evidence locally. The examples do not install packages, run shell commands, contact PyPI, or use credentials. They teach the decision logic a real release workflow needs.

## 💻 Code Example

This example builds a small package test plan. It does not install anything. It records which evidence exists and which deeper checks still need to happen.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class PackageTestEvidence:
    source_tests_passed: bool
    installed_import_test_recorded: bool
    cli_entry_point_tested: bool
    metadata_checked: bool
    package_data_checked: bool
    no_network_required: bool


def review_package_test_plan(evidence: PackageTestEvidence) -> list[str]:
    issues: list[str] = []

    if not evidence.source_tests_passed:
        issues.append("Source-tree tests must pass before package testing is meaningful")

    if not evidence.installed_import_test_recorded:
        issues.append("Installed import behavior still needs evidence")

    if not evidence.cli_entry_point_tested:
        issues.append("CLI entry-point behavior still needs a local test")

    if not evidence.metadata_checked:
        issues.append("Package metadata still needs review")

    if not evidence.package_data_checked:
        issues.append("Included package files still need review")

    if not evidence.no_network_required:
        issues.append("Package test workflow should not require package-index access")

    return issues


if __name__ == "__main__":
    demo = PackageTestEvidence(
        source_tests_passed=True,
        installed_import_test_recorded=False,
        cli_entry_point_tested=True,
        metadata_checked=True,
        package_data_checked=False,
        no_network_required=True,
    )

    for issue in review_package_test_plan(demo):
        print(issue)
```

The output is a review list, not a release approval. A package can pass these local checks and still need clean environment installation, artifact inspection, vulnerability review, and publishing approval.

## ⚠️ Common Mistakes

- Treating ordinary unit tests as proof that the package installs correctly.
- Forgetting that the current working directory can hide import problems.
- Testing a CLI by only checking that the parser exists.
- Assuming the distribution package name and import package name are always identical.
- Letting package tests contact live package indexes without a deliberate release workflow.

## 💡 Reminder

Package testing is release evidence. It should make uncertainty visible instead of pretending one green test command proves everything.

## 🧼 Clean-Code Lens

- Represent test evidence as structured data.
- Return all findings so reviewers can fix them together.
- Keep package testing local and deterministic at this stage.
- Separate test-plan review from real installation or publishing commands.
- Name checks after the risk they cover.

## 🧪 Practice Tasks

1. Add a field named `readme_examples_checked` to the evidence class.
2. Create an evidence object where source tests fail and predict the findings.
3. Write a short checklist for a local package test workflow.
4. Explain why "all unit tests passed" is not the same as "the package is ready."
5. List two checks that must happen after this local review passes.

## ✅ Knowledge Check

1. What question do source-tree tests answer?
2. What question do installed-package tests answer?
3. Why can the current working directory hide packaging mistakes?
4. Why should this beginner package test workflow avoid package-index access?
5. Which release gates remain after the local package test plan passes?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: development tree, function behavior, ordinary tests
END

QUESTION 2
BEGIN
  CONSIDER: installed project, package loading, entry point, user environment
END

QUESTION 3
BEGIN
  CONSIDER: sys.path, repository root, accidental local module loading
END

QUESTION 4
BEGIN
  CONSIDER: deterministic training, no credentials, no live index, local evidence
END

QUESTION 5
BEGIN
  CONSIDER: clean install, artifact inspection, security scan, publish approval
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: sys path initialization](https://docs.python.org/3.14/library/sys_path_init.html)
- [Python Packaging User Guide: src layout vs flat layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/)
- [Python Packaging User Guide: The packaging flow](https://packaging.python.org/en/latest/flow/)

## 🧭 Takeaways

- Source-tree tests are necessary, but they are not enough for release confidence.
- Packaged-project tests focus on installed behavior, names, metadata, entry points, and included files.
- A local deterministic package test plan prepares a project for deeper release gates.

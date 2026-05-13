# Dependency Hygiene Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain dependency hygiene in everyday language.
- Describe why dependencies affect reliability, security, performance, and maintenance.
- Separate necessary dependencies from convenient but avoidable dependencies.
- Build a small local dependency-purpose checklist.

## 🧠 Layman Explanation

A dependency is like hiring another team to do part of your project's job. That can be smart: you should not rebuild every tool yourself. But every outside package also brings someone else's release schedule, bugs, security issues, transitive dependencies, and future upgrade work.

> Key mental model: every dependency should earn its place by solving a real problem better than your project can solve it alone.

Dependency hygiene means keeping that outside help intentional. You record why the dependency exists, where it is needed, how strict its version range should be, and what evidence shows the project still works with it.

## 🌍 Why This Matters

In professional packaging, dependency decisions show up in code review, incident response, security audits, and release planning. A package with unclear dependencies is harder to install, harder to support, and more likely to break after an unrelated upstream release.

Dependency hygiene is not anti-library. Professional teams use libraries constantly. The habit is to avoid mystery dependencies, public metadata that points to private systems, and dependency lists that mix runtime needs with test-only tools.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Runtime dependency | Package needed by users when the package runs | Put in `[project].dependencies` |
| Optional dependency | Package needed only for a feature | Put under `[project.optional-dependencies]` |
| Development dependency | Tool needed by maintainers, not users | Put in dependency groups or tool-specific config |
| Version bound | Rule that limits acceptable versions | Avoid accidental unsupported upgrades |
| Dependency purpose | Human explanation of why the dependency exists | Helps reviews and future cleanup |
| Supply-chain risk | Risk from external code and release channels | Keep dependency count intentional |

## 💻 Code Example

This local script reviews a fictional dependency purpose list. It does not install anything or contact a package index.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class DependencyPurpose:
    name: str
    purpose: str
    category: str
    fallback_plan: str


def review_dependency_purposes(items: list[DependencyPurpose]) -> list[str]:
    findings: list[str] = []
    allowed_categories = {"runtime", "optional", "development"}

    for item in items:
        if item.category not in allowed_categories:
            findings.append(f"{item.name}: unknown category")
        if len(item.purpose.strip()) < 12:
            findings.append(f"{item.name}: purpose is too vague")
        if not item.fallback_plan.strip():
            findings.append(f"{item.name}: missing fallback plan")

    return findings


def main() -> None:
    dependencies = [
        DependencyPurpose("httpx", "call the fictional status API", "optional", "skip API sync"),
        DependencyPurpose("rich", "pretty terminal tables", "development", "plain text output"),
        DependencyPurpose("mystery", "useful", "runtime", ""),
    ]

    for finding in review_dependency_purposes(dependencies):
        print(finding)


if __name__ == "__main__":
    main()
```

The script checks human review evidence, not package validity. Later lessons will connect this idea to `pyproject.toml`.

## ⚠️ Common Mistakes

- Adding a package because it is popular without writing down the problem it solves.
- Putting test tools into runtime dependencies, making every user install tools they do not need.
- Leaving dependency version ranges so loose that future upgrades are accidental.
- Treating a dependency review as a replacement for tests, vulnerability review, and clean install checks.
- Copying dependency names from a private project into public examples.

## 💡 Reminder

Start dependency review with purpose: what job does this dependency do, and who needs it?

## 🧼 Clean-Code Lens

- Prefer standard-library tools when the task is small and clear.
- Keep optional integrations behind small functions or adapters.
- Avoid importing optional dependencies at module import time when only one feature needs them.
- Document why a dependency is runtime, optional, or development-only.
- Keep examples fictional and free of private indexes, tokens, internal URLs, and customer data.

## 🧪 Practice Tasks

1. Write purpose notes for three dependencies in a project you have seen.
2. Mark each dependency as runtime, optional, or development.
3. Pick one dependency and describe what the project would do without it.
4. Find one dependency that could be replaced by a standard-library feature in a small project.
5. Draft a dependency-review checklist for a code review.

## ✅ Knowledge Check

1. Why is a dependency more than just a line in a file?
2. What is the difference between runtime and development dependencies?
3. Why should optional features not force every user to install every extra package?
4. What is a fallback plan in dependency review?
5. Why is dependency hygiene a security and maintenance topic?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: external code, release schedule, bugs, transitive risk, support burden
END

QUESTION 2
BEGIN
  CONSIDER: user runtime need versus maintainer tooling need
END

QUESTION 3
BEGIN
  CONSIDER: smaller installs, feature boundaries, fewer unnecessary packages
END

QUESTION 4
BEGIN
  CONSIDER: degraded feature, standard-library replacement, clear user message
END

QUESTION 5
BEGIN
  CONSIDER: supply chain, upgrades, vulnerabilities, reliability, audit evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Python Packaging User Guide: Dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [Python Packaging User Guide: Writing your pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Dependency hygiene starts with explaining why each dependency exists.
- Runtime, optional, and development dependencies belong in different mental buckets.
- A dependency review is release evidence, not a replacement for tests or security checks.


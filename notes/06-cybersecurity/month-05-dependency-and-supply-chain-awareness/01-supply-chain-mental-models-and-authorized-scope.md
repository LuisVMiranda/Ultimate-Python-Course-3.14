# 01 - Supply-Chain Mental Models and Authorized Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain software supply-chain risk in everyday language.
- Distinguish dependency review from vulnerability exploitation.
- Identify direct dependencies, transitive dependencies, package indexes, and build environments.
- Use neutral review language for dependency concerns.
- Keep dependency analysis inside an authorized project scope.

## 🧠 Layman Explanation

A Python project is rarely built from only your code. It is more like a restaurant meal: your team cooks part of it, but ingredients come from suppliers. If one supplier sends the wrong ingredient, changes the recipe, or labels a box badly, your final meal can still be affected.

Dependencies are those outside ingredients. Supply-chain security is the habit of asking, "Where did this code come from, how did it get here, and can we repeat the same result tomorrow?"

> Mental model: dependency review is a receipt check, not a raid on the supplier.

## 🌍 Why This Matters

Real teams use open-source packages because they save time and provide tested functionality. That speed comes with responsibility. A package can be outdated, abandoned, replaced by a similarly named package, fetched from the wrong index, or installed differently on each machine.

Professional defenders do not start by accusing a package. They collect evidence, describe uncertainty clearly, and recommend review steps. This lesson is defensive and local-only: you will inspect approved project files, not attack package registries or download unknown code.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Review Question |
|---|---|---|
| Direct dependency | Package your project asks for explicitly | Why do we need it? |
| Transitive dependency | Package pulled in by another package | Do we know it exists in the environment? |
| Package index | Place packages are downloaded from | Is the source approved? |
| Lockfile | Record of exact resolved package versions | Can we rebuild the same environment? |
| Provenance | Evidence about origin and path | Can we explain where this artifact came from? |

Supply-chain awareness is not the same as panic. Most dependencies are ordinary engineering choices. The goal is to make those choices visible, repeatable, and reviewable.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DependencySignal:
    name: str
    source: str
    signal: str
    reviewer_question: str


def classify_dependency_line(line: str) -> DependencySignal | None:
    cleaned = line.strip()
    if not cleaned or cleaned.startswith("#"):
        return None

    if " @ " in cleaned or "://" in cleaned:
        name = cleaned.split("@", 1)[0].strip() or "unknown"
        return DependencySignal(
            name=name,
            source="direct_reference",
            signal="source_review_needed",
            reviewer_question="Is this URL, path, or VCS source approved for this project?",
        )

    operators = ["==", "~=", ">=", "<=", ">", "<"]
    for operator in operators:
        if operator in cleaned:
            name = cleaned.split(operator, 1)[0].strip()
            return DependencySignal(
                name=name,
                source="version_specifier",
                signal="version_policy_review",
                reviewer_question="Does this version policy match the team's update and lockfile rules?",
            )

    return DependencySignal(
        name=cleaned,
        source="bare_name",
        signal="unpinned_dependency_review",
        reviewer_question="Should this dependency be pinned or resolved through a lockfile?",
    )


sample_lines = [
    "requests==2.32.0",
    "internal-client @ https://packages.example.invalid/internal-client-1.0.tar.gz",
    "flask",
    "# development note",
]

for line in sample_lines:
    signal = classify_dependency_line(line)
    if signal is not None:
        print(signal)
```

The code does not install anything. It reads text and creates review signals a human can discuss.

## ⚠️ Common Mistakes

- Treating every dependency warning as proof of compromise.
- Running unknown installation commands while "checking" a package.
- Ignoring transitive dependencies because they are not written in the main file.
- Publishing internal package names in public reports.
- Forgetting that build machines and developer laptops are part of the supply chain.

## 💡 Reminder

Supply-chain review should reduce uncertainty. It should not create dramatic claims without evidence.

## 🧼 Clean-Code Lens

- Keep parsing separate from reporting.
- Use structured objects for review signals.
- Normalize names before comparing them.
- Preserve enough evidence for review without exposing secrets or internal URLs.
- Make every label testable.

## 🧪 Practice Tasks

1. Add a label for editable installs that start with `-e`.
2. Add a `scope_note` field that says the input came from an approved local file.
3. Write one neutral sentence for a direct URL dependency.
4. List three places a dependency can affect a project besides production runtime.
5. Explain why the example avoids network calls.

## ✅ Knowledge Check

1. What is the difference between a direct dependency and a transitive dependency?
2. Why is dependency review not the same as proving a package is malicious?
3. Why can a build environment be part of the supply chain?
4. What is risky about installing a package while investigating it?
5. Why should internal package names be treated carefully?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: declared by project, pulled by another dependency
END

CHECK 2
BEGIN
  CONSIDER: evidence, uncertainty, human review, neutral labels
END

CHECK 3
BEGIN
  CONSIDER: install step, tests, artifacts, credentials, deployment
END

CHECK 4
BEGIN
  CONSIDER: code execution, scripts, untrusted source, sandbox
END

CHECK 5
BEGIN
  CONSIDER: private names, dependency confusion, operational privacy
END
```

## 🔗 Resources

- [Python 3.14 `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: install packages with pip and venv](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)
- [OWASP CI/CD Security Risks: Dependency Chain Abuse](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-03-Dependency-Chain-Abuse)

## 🧭 Takeaways

- Dependencies are part of the software supply chain.
- Defensive review focuses on origin, repeatability, evidence, and scope.
- Good supply-chain reporting asks clear questions before making strong claims.

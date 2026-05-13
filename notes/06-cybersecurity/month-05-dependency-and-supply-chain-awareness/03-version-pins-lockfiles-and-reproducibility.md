# 03 - Version Pins, Lockfiles, and Reproducibility

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain version pins and lockfiles in beginner-friendly terms.
- Identify bare dependencies, exact pins, compatible-release ranges, and broad minimums.
- Explain why repeatable environments matter for security and debugging.
- Label direct references and missing hashes for review.
- Build a small local policy checker for dependency strings.

## 🧠 Layman Explanation

If a dependency file says `requests`, it is like saying "buy some milk." If it says `requests==2.32.0`, it is like saying "buy this exact brand and size." If it includes hashes in a lockfile, it is closer to checking the seal on the bottle.

Pins and lockfiles help teams rebuild the same environment later. They do not make a dependency automatically safe, but they reduce surprise.

> Mental model: a repeatable install is easier to review than a moving target.

## 🌍 Why This Matters

Security work often depends on recreating behavior. If yesterday's build used one version and today's build silently resolves another, debugging and incident response become harder. Reproducibility also supports code review because reviewers can see whether a change intentionally updates a package.

This lesson keeps the focus on local policy signals. It does not claim that every unpinned dependency is wrong. Some libraries use ranges intentionally. The professional move is to label what needs a team decision.

## 📚 Concept Walkthrough

| Pattern | Plain Meaning | Review Signal |
|---|---|---|
| `package` | Any allowed version | Needs pin or lockfile context |
| `package==1.2.3` | Exact version | More repeatable, still needs update process |
| `package>=1.2` | Minimum only | Can drift to newer versions |
| `package~=1.2` | Compatible-release range | Bounded, but still range-based |
| `package @ URL` | Direct reference | Source approval and integrity review |

Lockfiles vary by tool. The important beginner habit is to ask whether exact resolved versions and integrity evidence exist somewhere in the project workflow.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VersionPolicyFinding:
    raw: str
    label: str
    evidence: str
    next_step: str


def classify_version_policy(requirement: str) -> VersionPolicyFinding:
    raw = requirement.strip()

    if not raw:
        return VersionPolicyFinding(raw, "empty_line", "line has no dependency", "Ignore blank lines.")

    if raw.startswith("-e ") or raw.startswith("--editable"):
        return VersionPolicyFinding(raw, "editable_install_review", "editable install can execute local project code", "Confirm this is development-only.")

    if " @ " in raw or "://" in raw:
        return VersionPolicyFinding(raw, "direct_reference_review", "dependency points to a direct source", "Confirm source approval and integrity evidence.")

    if "==" in raw and "--hash=" in raw:
        return VersionPolicyFinding(raw, "exact_pin_with_hash", "exact version includes hash evidence", "Confirm the hash came from an approved lock workflow.")

    if "==" in raw:
        return VersionPolicyFinding(raw, "exact_pin_review", "exact version is declared", "Confirm update cadence and vulnerability review.")

    if "~=" in raw:
        return VersionPolicyFinding(raw, "compatible_range_review", "compatible-release range is declared", "Confirm whether lockfile resolves the final version.")

    if any(operator in raw for operator in [">=", ">", "<=", "<", "!="]):
        return VersionPolicyFinding(raw, "broad_range_review", "range can resolve differently over time", "Confirm lockfile or resolver policy.")

    return VersionPolicyFinding(raw, "unpinned_dependency_review", "no version policy is visible", "Add a pin, lockfile, or documented reason.")


samples = [
    "requests==2.32.0",
    "flask>=3",
    "httpx~=0.27",
    "internal-client @ https://packages.example.invalid/internal-client-1.0.tar.gz",
    "rich",
]

for sample in samples:
    print(classify_version_policy(sample))
```

This checker labels policy signals. It does not decide whether the dependency is approved.

## ⚠️ Common Mistakes

- Saying exact pins are a complete security solution.
- Updating dependencies without recording why the update happened.
- Ignoring hashes or lockfiles because they feel like tool-specific details.
- Treating every version range as careless.
- Letting direct URLs bypass normal review.

## 💡 Reminder

The strongest dependency workflow combines declared intent, resolved versions, integrity evidence, review, and a repeatable install process.

## 🧼 Clean-Code Lens

- Return labels with evidence and next steps.
- Keep policy rules explicit and easy to test.
- Avoid downloading packages in policy-check examples.
- Separate exact pins from hash-backed lock entries.
- Treat direct references as a source review, not an automatic verdict.

## 🧪 Practice Tasks

1. Add a label for `!=` exclusions.
2. Add a `has_lockfile` parameter that changes the next step for broad ranges.
3. Add one test for `package==1.0 --hash=sha256:abc`.
4. Write a neutral report sentence for `flask>=3`.
5. Explain how exact pins can still become outdated.

## ✅ Knowledge Check

1. Why does a bare dependency name create review uncertainty?
2. What does an exact pin improve?
3. Why can a broad range resolve differently over time?
4. Why are hashes useful in a dependency workflow?
5. Why should direct references receive source approval review?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: resolver choice, moving target, no visible version
END

CHECK 2
BEGIN
  CONSIDER: repeatability, reviewable update, debugging
END

CHECK 3
BEGIN
  CONSIDER: newer releases, resolver behavior, time drift
END

CHECK 4
BEGIN
  CONSIDER: integrity, expected artifact, tamper evidence
END

CHECK 5
BEGIN
  CONSIDER: URL, VCS, internal source, provenance, approval
END
```

## 🔗 Resources

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python Packaging User Guide: dependency specifiers](https://packaging.python.org/en/latest/specifications/dependency-specifiers/)
- [pip documentation: Repeatable Installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)
- [OWASP CI/CD Security Risks: Improper Artifact Integrity Validation](https://owasp.org/www-project-top-10-ci-cd-security-risks/CICD-SEC-09-Improper-Artifact-Integrity-Validation)

## 🧭 Takeaways

- Pins and lockfiles make dependency behavior easier to repeat and review.
- Ranges are not automatically wrong, but they need resolver and lockfile context.
- Direct references should trigger source, integrity, and approval questions.

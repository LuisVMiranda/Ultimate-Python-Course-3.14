# Lock Files And Repeatable Environments

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between dependency declarations, constraints, and lock-file evidence.
- Describe why applications and libraries often treat locks differently.
- Review local lock notes without claiming they prove package safety.
- Build a small repeatability checklist for dependency review.

## 🧠 Layman Explanation

Dependency metadata says what kinds of packages should fit. A lock file records the exact set that was chosen for one environment at one moment. The metadata is the recipe; the lock file is a shopping receipt for one run of that recipe.

> Key mental model: declarations describe compatibility; locks record one resolved environment.

Both are useful. The mistake is pretending they do the same job.

## 🌍 Why This Matters

Teams need repeatable installs for tests, builds, and releases. A lock file can help reproduce a known environment, especially for applications. A reusable library still needs honest dependency metadata because it must coexist inside many user environments.

Dependency hygiene review should ask which evidence exists: declared dependencies, documented constraints, lock or freeze evidence, tests, build logs, artifact inspection, vulnerability review, and approval notes.

## 📚 Concept Walkthrough

| Evidence | Purpose | Limitation |
|---|---|---|
| `dependencies` | Declares runtime compatibility | Does not record one exact resolution |
| Constraint file | Narrows versions for a workflow | Tool-specific and policy-specific |
| Lock file | Records exact resolved packages | May be environment-specific |
| Test evidence | Shows behavior under a selected environment | Does not cover every future resolution |
| Review notes | Explain why choices were made | Must be kept current |

## 💻 Code Example

This script reviews local repeatability notes for a fictional release. It checks for metadata, lock evidence, test evidence, and a warning when the project claims a lock proves everything.

```python
from dataclasses import dataclass
from pathlib import Path
import json


@dataclass(frozen=True)
class RepeatabilityEvidence:
    has_pyproject: bool
    has_lock_note: bool
    has_test_note: bool
    claims_lock_proves_security: bool


def create_demo_evidence(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\n"
        "name = 'ledger-tools'\n"
        "version = '0.8.0'\n"
        "requires-python = '>=3.14'\n"
        "dependencies = ['python-dateutil>=2.9']\n",
        encoding="utf-8",
    )
    (root / "lock-review.json").write_text(
        json.dumps(
            {
                "tool": "fictional-local-resolver",
                "environment": "python-3.14-training",
                "lock_file_reviewed": True,
                "tests_passed": True,
                "claim": "Lock evidence supports repeatability but does not prove security.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def read_evidence(root: Path) -> RepeatabilityEvidence:
    lock_path = root / "lock-review.json"
    lock_text = lock_path.read_text(encoding="utf-8") if lock_path.exists() else ""
    lower_lock_text = lock_text.lower()

    return RepeatabilityEvidence(
        has_pyproject=(root / "pyproject.toml").exists(),
        has_lock_note=lock_path.exists(),
        has_test_note='"tests_passed": true' in lower_lock_text,
        claims_lock_proves_security="proves security" in lower_lock_text,
    )


def review_repeatability(evidence: RepeatabilityEvidence) -> list[str]:
    findings: list[str] = []
    if not evidence.has_pyproject:
        findings.append("missing pyproject.toml")
    if not evidence.has_lock_note:
        findings.append("missing lock review note")
    if not evidence.has_test_note:
        findings.append("missing test evidence note")
    if evidence.claims_lock_proves_security:
        findings.append("lock file claim is too strong")
    return findings


def main() -> None:
    root = Path("generated/month08-repeatability")
    create_demo_evidence(root)
    findings = review_repeatability(read_evidence(root))

    if findings:
        print("\n".join(findings))
    else:
        print("repeatability evidence ready for review")


if __name__ == "__main__":
    main()
```

The output is intentionally cautious. A lock note can support repeatability, but it does not replace metadata review, vulnerability checks, clean install testing, or release approval.

## ⚠️ Common Mistakes

- Saying "we have a lock file" as if it proves the package is secure.
- Using exact runtime pins as a substitute for a lock workflow.
- Releasing a library with dependency metadata that only works in the maintainer's locked environment.
- Forgetting that lock files may depend on Python version, operating system, platform tags, or tool behavior.
- Committing generated lock evidence that contains private indexes, tokens, usernames, or internal paths.

## 💡 Reminder

Use lock evidence to reproduce one environment; use dependency metadata to communicate compatibility.

## 🧼 Clean-Code Lens

- Keep review evidence structured and small.
- Separate metadata checks from lock evidence checks.
- Treat lock files and constraints as tool-specific unless the project standard says otherwise.
- Redact private paths, indexes, credentials, and usernames before public examples.
- Keep generated review reports deterministic so they can be compared over time.

## 🧪 Practice Tasks

1. Add a `python_version` field to the lock review note and check that it starts with `3.14`.
2. Change the claim to "lock proves security" and confirm the warning appears.
3. Add a `private-index` marker and write a finding that blocks release review.
4. Write two sentences explaining why a reusable library still needs broad dependency tests.
5. Draft a release checklist that separates metadata, lock evidence, tests, and security review.

## ✅ Knowledge Check

1. How is a dependency declaration different from a lock file?
2. Why might an application rely more heavily on lock evidence than a reusable library?
3. What should a lock file not claim by itself?
4. Why can lock evidence be environment-specific?
5. What private information should be kept out of public lock examples?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: compatibility rule versus exact resolved environment
END

QUESTION 2
BEGIN
  CONSIDER: deployed app, controlled environment, reproducible release
END

QUESTION 3
BEGIN
  CONSIDER: security proof, vulnerability status, behavioral correctness
END

QUESTION 4
BEGIN
  CONSIDER: Python version, OS, platform tags, resolver behavior
END

QUESTION 5
BEGIN
  CONSIDER: tokens, private indexes, usernames, internal paths, customer data
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: pylock.toml Specification](https://packaging.python.org/en/latest/specifications/pylock-toml/)
- [Python Packaging User Guide: Managing Application Dependencies](https://packaging.python.org/en/latest/tutorials/managing-dependencies/)

## 🧭 Takeaways

- Dependency metadata and lock evidence solve different problems.
- Lock files help repeat one resolved environment, not prove all future installs.
- Public examples must avoid private indexes, credentials, internal paths, and real user data.


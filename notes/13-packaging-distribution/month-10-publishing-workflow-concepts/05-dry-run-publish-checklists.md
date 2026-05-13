# Dry-Run Publish Checklists

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a dry-run publish checklist should prove.
- Separate blocking release issues from warnings and later gates.
- Create a local checklist report from fictional release evidence.
- Explain why a checklist should be deterministic and reviewable.

## 🧠 Layman Explanation

A dry-run publish checklist is a practice inspection. It asks the same questions a release owner should ask before the real upload, but it stops before doing anything public. It should be strict enough to block weak releases and clear enough that another person can review the decision.

> Key mental model: a dry-run checklist is a release conversation written down as evidence.

This lesson uses local fictional evidence only. It does not build packages, install packages, upload files, call package indexes, read credentials, or run shell commands.

## 🌍 Why This Matters

Teams need repeatable release decisions. If every release depends on memory, mood, or whoever is online, quality drifts. A checklist makes expectations visible: metadata, tests, artifact review, docs, version history, index target, approval, and security boundaries.

A good checklist also records what it did not prove. That honesty helps future maintainers trust the report.

## 📚 Concept Walkthrough

| Checklist Area | Blocking Question | Later Gate |
|---|---|---|
| Metadata | Is package identity complete? | Project page rendering |
| Tests | Did local behavior checks pass? | Clean install in isolated environment |
| Artifacts | Are planned files listed and aligned? | Archive content and hash review |
| Index target | Is rehearsal versus production clear? | Actual index permission check |
| Approval | Is a release owner recorded? | Final human approval |
| Security | Are private markers absent? | Full supply-chain review |

## 💻 Code Example

Run this script from a practice folder. It writes a dry-run checklist report under `generated/month10-dry-run-checklist/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json


@dataclass(frozen=True)
class ReleaseEvidence:
    package_name: str
    version: str
    has_wheel: bool
    has_source_distribution: bool
    tests_passed: bool
    docs_reviewed: bool
    artifact_reviewed: bool
    index_target: str
    release_owner: str
    private_markers: tuple[str, ...]


EVIDENCE = ReleaseEvidence(
    package_name="ledger-tools",
    version="1.4.0",
    has_wheel=True,
    has_source_distribution=True,
    tests_passed=True,
    docs_reviewed=True,
    artifact_reviewed=False,
    index_target="testpypi",
    release_owner="packaging-maintainer",
    private_markers=(),
)


def checklist_items(evidence: ReleaseEvidence) -> tuple[dict[str, object], ...]:
    return (
        {
            "name": "package identity",
            "passed": bool(evidence.package_name and evidence.version),
            "blocks_publish": True,
            "detail": "Package name and version are recorded.",
        },
        {
            "name": "artifact pair",
            "passed": evidence.has_wheel and evidence.has_source_distribution,
            "blocks_publish": True,
            "detail": "Wheel and source distribution are both planned.",
        },
        {
            "name": "local tests",
            "passed": evidence.tests_passed,
            "blocks_publish": True,
            "detail": "Local package tests passed.",
        },
        {
            "name": "documentation",
            "passed": evidence.docs_reviewed,
            "blocks_publish": True,
            "detail": "README and release notes were reviewed.",
        },
        {
            "name": "artifact inspection",
            "passed": evidence.artifact_reviewed,
            "blocks_publish": True,
            "detail": "Planned files were inspected before upload.",
        },
        {
            "name": "index target",
            "passed": evidence.index_target in {"testpypi", "pypi"},
            "blocks_publish": True,
            "detail": f"Target index is {evidence.index_target}.",
        },
        {
            "name": "release owner",
            "passed": bool(evidence.release_owner.strip()),
            "blocks_publish": True,
            "detail": "Release owner is recorded.",
        },
        {
            "name": "private marker scan",
            "passed": not evidence.private_markers,
            "blocks_publish": True,
            "detail": "No private markers were found in local evidence.",
        },
    )


def build_checklist_report(evidence: ReleaseEvidence) -> dict[str, object]:
    items = checklist_items(evidence)
    blocking_failures = [
        item["name"]
        for item in items
        if item["blocks_publish"] and not item["passed"]
    ]
    return {
        "package_name": evidence.package_name,
        "version": evidence.version,
        "index_target": evidence.index_target,
        "items": list(items),
        "blocking_failures": blocking_failures,
        "ready_for_release_owner_decision": not blocking_failures,
        "live_publish_attempted": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local dry-run publish checklist.")
    parser.add_argument("--output", default="generated/month10-dry-run-checklist/report.json")
    args = parser.parse_args()

    report = build_checklist_report(EVIDENCE)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

This example intentionally records a blocking failure because `artifact_reviewed` is `False`. A checklist that blocks release when evidence is missing is doing its job.

## ⚠️ Common Mistakes

- Designing checklists that always pass.
- Hiding failed items in prose instead of structured fields.
- Forgetting to state whether a live publish was attempted.
- Mixing warnings, blockers, and future gates into one vague status.
- Letting checklist code perform the upload it is supposed to review.

## 💡 Reminder

A dry-run checklist should be boring, explicit, and willing to block release.

## 🧼 Clean-Code Lens

- Represent checklist items as structured data.
- Keep gate decisions deterministic.
- Include both the human-readable detail and machine-readable pass/fail state.
- Record blocking failures clearly instead of hiding them behind a vague status.
- Keep upload behavior out of checklist code.

## 🧪 Practice Tasks

1. Set `artifact_reviewed=True` and predict the report status.
2. Add a warning-only item for "release announcement drafted."
3. Add a private marker and explain the blocker.
4. Change the index target to `unknown` and describe the report.
5. Write a short paragraph explaining what this checklist does not prove.

## ✅ Knowledge Check

1. What should a dry-run publish checklist prove?
2. Why should missing artifact inspection block release?
3. Why does the report include `live_publish_attempted`?
4. Why are structured checklist items better than a paragraph alone?
5. What remains after the checklist passes?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: local evidence, gates, readiness discussion
END

QUESTION 2
BEGIN
  CONSIDER: file contents, release artifact, user impact
END

QUESTION 3
BEGIN
  CONSIDER: audit clarity, no upload, dry-run boundary
END

QUESTION 4
BEGIN
  CONSIDER: reviewability, automation, exact failed gate
END

QUESTION 5
BEGIN
  CONSIDER: final approval, real permissions, real upload, post-release monitoring
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Using TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/)
- [PyPI Docs: Trusted Publishing security model and considerations](https://docs.pypi.org/trusted-publishers/security-model/)

## 🧭 Takeaways

- Dry-run checklists turn release judgment into reviewable evidence.
- Good checklists block when important evidence is missing.
- Passing a checklist prepares a release-owner decision; it does not replace one.

# Credentials, Trusted Publishing, And Approval Gates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why publishing credentials deserve special handling.
- Describe trusted publishing at a beginner-friendly level.
- Check a fictional release policy for approval and credential-safety gaps.
- Explain why this lesson avoids real tokens, workflow secrets, uploads, and private indexes.

## 🧠 Layman Explanation

Publishing credentials are like keys to a public storefront. If the wrong person or workflow gets the key, they can put something on the shelf under your project name. Trusted publishing can reduce long-lived secret handling by letting a configured automation identity request short-lived publishing access, but it still needs careful approval and workflow security.

> Key mental model: trusted publishing reduces one credential risk, but it does not make every release trustworthy.

This lesson uses fictional policy data. It does not contain real credentials, create secrets, contact PyPI, contact TestPyPI, run CI, or upload packages.

## 🌍 Why This Matters

Package publishing is a supply-chain security event. Users trust the project name, version, files, and release notes. A secure workflow needs least privilege, small approval surfaces, documented release ownership, and clear separation between untrusted changes and publishing authority.

Even when trusted publishing is available, teams must protect the workflow that can request publish access.

## 📚 Concept Walkthrough

| Control | Plain Meaning | Why It Matters |
|---|---|---|
| Project-scoped credential | Access limited to one package | Reduces blast radius |
| Trusted publisher | Configured automation identity | Avoids storing long-lived upload secrets |
| Approval gate | Human release decision | Prevents accidental or rushed release |
| Protected workflow | Narrow publish automation | Reduces supply-chain risk |
| Secret scanning | Check for private material | Prevents accidental leaks |

## 💻 Code Example

Run this script from a practice folder. It writes a fictional release-policy report under `generated/month10-credential-policy/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json


@dataclass(frozen=True)
class ReleasePolicy:
    project_name: str
    trusted_publisher_configured: bool
    workflow_name: str
    workflow_has_publish_only_purpose: bool
    release_owner: str
    reviewer_count: int
    accepts_third_party_publish_changes: bool
    stores_long_lived_upload_secret: bool
    private_markers_found: tuple[str, ...]


POLICY = ReleasePolicy(
    project_name="ledger-tools",
    trusted_publisher_configured=True,
    workflow_name="release.yml",
    workflow_has_publish_only_purpose=True,
    release_owner="packaging-maintainer",
    reviewer_count=2,
    accepts_third_party_publish_changes=False,
    stores_long_lived_upload_secret=False,
    private_markers_found=(),
)


def review_policy(policy: ReleasePolicy) -> dict[str, object]:
    issues: list[str] = []
    warnings: list[str] = []

    if not policy.trusted_publisher_configured and not policy.stores_long_lived_upload_secret:
        issues.append("No publishing authentication path is documented")
    if policy.stores_long_lived_upload_secret:
        warnings.append("Long-lived upload secret requires stricter rotation and storage review")
    if policy.workflow_name != "release.yml":
        warnings.append("Publish workflow should be easy to identify during review")
    if not policy.workflow_has_publish_only_purpose:
        issues.append("Publish authority is mixed with unrelated workflow duties")
    if not policy.release_owner.strip():
        issues.append("Release owner is missing")
    if policy.reviewer_count < 2:
        issues.append("At least two reviewers should approve a public release")
    if policy.accepts_third_party_publish_changes:
        issues.append("Untrusted publish-workflow changes must not be auto-approved")
    if policy.private_markers_found:
        issues.append("Private markers were found in release policy evidence")

    return {
        "project": policy.project_name,
        "trusted_publisher_configured": policy.trusted_publisher_configured,
        "workflow_name": policy.workflow_name,
        "release_owner": policy.release_owner,
        "reviewer_count": policy.reviewer_count,
        "issues": issues,
        "warnings": warnings,
        "credential_material_in_report": False,
        "ready_for_release_owner_review": not issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local credential-policy report.")
    parser.add_argument("--output", default="generated/month10-credential-policy/report.json")
    args = parser.parse_args()

    report = review_policy(POLICY)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {output_path}")
    return 0 if report["ready_for_release_owner_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
```

The report records whether credential material appears in the report. A release checklist should never print secrets for convenience.

## ⚠️ Common Mistakes

- Storing long-lived upload credentials when trusted publishing would be safer.
- Assuming trusted publishing proves the code is safe.
- Letting every CI workflow have publish authority.
- Approving publish-workflow changes from untrusted sources without special review.
- Printing sensitive material into logs, reports, or tutorials.

## 💡 Reminder

Treat the workflow that can publish like a credential. Protect who can edit it, trigger it, and approve it.

## 🧼 Clean-Code Lens

- Keep policy review data separate from any real secret storage.
- Report warnings separately from blocking issues.
- Make reviewer count and release owner explicit.
- Avoid copying credential examples into code, docs, or generated reports.
- Prefer least-privilege workflow design before automation convenience.

## 🧪 Practice Tasks

1. Set `reviewer_count` to `1` and explain the issue.
2. Set `workflow_has_publish_only_purpose` to `False` and describe the risk.
3. Add a private marker and explain why the report blocks release-owner review.
4. Change the workflow name and decide whether it should block or warn.
5. Write a three-line policy for who may approve a public package release.

## ✅ Knowledge Check

1. What risk does trusted publishing reduce?
2. What risk does trusted publishing not remove?
3. Why should a publish workflow have a narrow purpose?
4. Why should release reports avoid credential material?
5. Why are approval gates part of secure packaging?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: long-lived secret, short-lived access, automation identity
END

QUESTION 2
BEGIN
  CONSIDER: unsafe code, compromised workflow, bad approval
END

QUESTION 3
BEGIN
  CONSIDER: least privilege, small review surface, supply chain
END

QUESTION 4
BEGIN
  CONSIDER: logs, reports, leak prevention, public artifacts
END

QUESTION 5
BEGIN
  CONSIDER: accountability, human judgment, irreversible release
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [PyPI Docs: Publishing to PyPI with a Trusted Publisher](https://docs.pypi.org/trusted-publishers/)
- [PyPI Docs: Trusted Publishing security model and considerations](https://docs.pypi.org/trusted-publishers/security-model/)
- [Python Packaging User Guide: Publishing package distribution releases using GitHub Actions CI/CD workflows](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/)

## 🧭 Takeaways

- Publishing credentials and publish workflows are supply-chain security controls.
- Trusted publishing is useful, but it still depends on workflow integrity and approval discipline.
- Release reports should prove readiness without exposing secrets.

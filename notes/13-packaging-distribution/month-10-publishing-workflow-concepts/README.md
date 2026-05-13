# Month 10: Publishing Workflow Concepts

## 🎯 Month Goal

By the end of this month, learners can explain the difference between building, testing, dry-run review, TestPyPI rehearsal, and real publishing. They can create a local dry-run publish checklist that checks metadata, artifacts, index boundaries, approval gates, and credential safety without uploading anything.

This month stays local-only. Learners inspect fictional package metadata and release evidence, write deterministic reports under `generated/`, and practice saying "not ready" when evidence is incomplete. They do not publish packages, contact package indexes, store credentials, or run upload commands.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Publishing workflow mental models | Explain the release path from local evidence to public index. |
| 2 | TestPyPI and index boundaries | Distinguish rehearsal indexes from production indexes. |
| 3 | Artifacts, versions, and approvals | Check artifact selection, version immutability, and release gates. |
| 4 | Dry-run publish checklist | Build a deterministic local report for publish readiness. |

## Lessons

1. `01-publishing-workflow-mental-models.md`
2. `02-testpypi-and-index-boundaries.md`
3. `03-artifact-selection-and-version-immutability.md`
4. `04-credentials-trusted-publishing-and-approval-gates.md`
5. `05-dry-run-publish-checklists.md`
6. `06-dry-run-publish-checklist-capstone.md`

## Capstone

Learners build a dry-run publish checklist generator for a fictional package. The tool creates controlled local release evidence, checks metadata, artifacts, version history, index target, approval gates, trusted-publishing readiness, and private-marker risk, then writes a JSON report under `generated/`.

## Quality Gates

- Learner can distinguish build, test, dry-run review, TestPyPI rehearsal, and production publishing.
- Learner can explain why TestPyPI is useful but not the same as PyPI.
- Learner can check artifact/version alignment before publish.
- Learner can explain why credentials and trusted publishers require approval gates.
- Learner can produce local publish-readiness evidence without uploads, credentials, private indexes, or package-index calls.
- Learner can identify which gates remain after a dry-run checklist passes.

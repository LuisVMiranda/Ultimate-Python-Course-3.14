# Month 06: Versioning And Changelogs

## 🎯 Month Goal

By the end of this month, learners can explain Python package versions as public release labels, keep version evidence aligned across project files and artifacts, write useful changelog entries, and prepare a local versioned-release workflow before any publishing step.

This month does not publish packages or use credentials. The professional habit is to make every release traceable before it leaves the developer's machine.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Version mental models | Explain why package versions are release promises, not decorations. |
| 2 | Metadata alignment | Compare `pyproject.toml`, package code, changelog entries, and artifact names. |
| 3 | Changelogs and release notes | Write evidence-based changelog entries for users and teammates. |
| 4 | Versioned release workflow | Build a local report that catches version drift before publishing. |

## Lessons

1. `01-versioning-mental-models.md`
2. `02-pyproject-version-and-source-of-truth.md`
3. `03-pre-releases-post-releases-and-local-labels.md`
4. `04-changelogs-that-explain-user-impact.md`
5. `05-version-artifact-alignment-checks.md`
6. `06-versioned-release-workflow-capstone.md`

## Capstone

Learners build a local versioned-release reviewer for a fictional package. The reviewer creates controlled project files and artifact names, checks version consistency, scans a changelog entry, rejects private markers, and writes a local release report under a generated workspace folder.

## Quality Gates

- Learner can distinguish project version, package metadata, artifact filename, tag, changelog entry, and release note.
- Learner can explain why Python packaging versions should follow PyPA/PEP 440 rules.
- Learner can keep version checks local and free of publishing credentials.
- Learner can write changelog entries that describe user-visible impact instead of vague commit noise.
- Learner can produce a deterministic release-readiness report before any upload workflow.


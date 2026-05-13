# Month 05: Wheels And Source Distributions

## 🎯 Month Goal

By the end of this month, learners can explain what Python build artifacts are, distinguish wheels from source distributions, inspect local artifact contents safely, and prepare a local release-artifact checklist before any publishing workflow.

This month does not ask learners to upload anything. The professional habit is to understand and verify artifacts locally before trusting a package index, release job, or installer.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Artifact mental models | Explain source tree, metadata, wheel, sdist, and release. |
| 2 | Local build commands | Know which command creates which artifact without treating commands as magic. |
| 3 | Wheel and sdist inspection | Inspect ZIP and tar archives safely before installation or upload. |
| 4 | Release checks | Build a local artifact review checklist and capstone report. |

## Lessons

1. `01-release-artifact-mental-models.md`
2. `02-local-build-commands-and-dist-folder.md`
3. `03-inspecting-wheel-archives.md`
4. `04-inspecting-source-distributions.md`
5. `05-install-test-boundaries-and-artifact-checklists.md`
6. `06-local-release-artifact-capstone.md`

## Capstone

Learners build a local release-artifact reviewer for a fictional pure-Python utility. The reviewer creates controlled demo artifacts, inspects wheel and sdist contents, checks metadata signals, rejects unsafe archive paths, and writes a small report under a generated workspace folder.

## Quality Gates

- Learner can explain why a source tree, wheel, sdist, and published release are different things.
- Learner can inspect a wheel as a ZIP archive and a source distribution as a tar archive without extracting untrusted files.
- Learner can identify missing metadata, unsafe archive member names, and artifact naming mismatches.
- Learner can describe local build commands as documented steps, not hidden automation.
- Learner can keep release checks local, reproducible, and free of credentials or private package indexes.


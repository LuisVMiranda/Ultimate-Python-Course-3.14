# Month 11: Reproducible Builds

## 🎯 Month Goal

By the end of this month, learners can explain reproducible build evidence in practical terms: the same source, build inputs, environment notes, and artifact review should lead to a package release that another maintainer can inspect and trust. They can create local build verification notes that record source files, artifact hashes, archive contents, environment facts, and remaining human-review gates.

This month stays local-only. Learners create fictional package evidence under `generated/`, inspect files with the Python standard library, and write deterministic reports. They do not install packages, build real wheels, upload artifacts, contact package indexes, read credentials, or use private indexes.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Reproducibility mental models | Explain the difference between repeatability, reproducibility, and release trust. |
| 2 | Build inputs and environment records | Identify source, metadata, tool, platform, and timestamp inputs. |
| 3 | Artifact hashes and archive contents | Compare artifacts using hashes and safe archive inspection. |
| 4 | Build verification notes | Produce a review-ready local report for release evidence. |

## Lessons

1. `01-reproducible-build-mental-models.md`
2. `02-build-inputs-and-environment-records.md`
3. `03-artifact-hashes-and-comparison.md`
4. `04-source-and-wheel-content-review.md`
5. `05-build-verification-notes.md`
6. `06-build-verification-notes-capstone.md`

## Capstone

Learners build a local build verification notes generator for a fictional package release. The tool creates controlled source files, metadata, fake artifacts, and environment notes; calculates hashes; checks archive contents; detects private markers; and writes a JSON verification report under `generated/`.

## Quality Gates

- Learner can explain why reproducibility is evidence, not magic.
- Learner can distinguish source input, build metadata, build environment, artifact contents, and release approval.
- Learner can calculate and compare artifact hashes without trusting file names alone.
- Learner can inspect source-distribution and wheel-shaped archives safely.
- Learner can write build verification notes that separate facts, warnings, blockers, and remaining review gates.
- Learner can keep the workflow local-only with no uploads, credentials, private indexes, or package-index calls.

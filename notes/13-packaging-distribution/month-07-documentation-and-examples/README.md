# Month 07: Documentation And Examples

## 🎯 Month Goal

By the end of this month, learners can write package documentation that helps a user decide whether to install a project, install it safely, run the first useful command, and understand what evidence supports the release.

This month stays local-only. Learners write and validate README-style files, example commands, and support notes without publishing packages, calling package indexes, or exposing private paths.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | README mental models | Explain documentation as a user contract. |
| 2 | Setup and quickstart examples | Write install and usage sections that match the package shape. |
| 3 | Metadata and support consistency | Keep README, `pyproject.toml`, project URLs, and troubleshooting notes aligned. |
| 4 | Documentation validation | Build a local README review report before release. |

## Lessons

1. `01-readme-as-user-contract.md`
2. `02-installation-and-quickstart-sections.md`
3. `03-examples-that-match-package-behavior.md`
4. `04-metadata-links-and-project-urls.md`
5. `05-troubleshooting-faq-and-support-boundaries.md`
6. `06-user-ready-readme-capstone.md`

## Capstone

Learners build a local README readiness reviewer for a fictional package. The reviewer creates controlled README and `pyproject.toml` files, checks required documentation sections, compares documented commands with package metadata, rejects private markers, and writes a JSON report under `generated/`.

## Quality Gates

- Learner can explain why package documentation is part of release quality.
- Learner can distinguish documented commands from commands executed by code.
- Learner can keep examples realistic, safe, local, and consistent with package metadata.
- Learner can check README sections, links, support boundaries, and privacy markers before release.
- Learner can produce a deterministic documentation-readiness report.


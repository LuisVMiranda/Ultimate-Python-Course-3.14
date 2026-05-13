# Month 11: Deployment and Update Strategy

## 🎯 Month Goal

This month teaches learners how cautious device teams prepare software for release without pretending that a local script is a real fleet updater. By the end, learners can build a simulation-only device release checklist that validates release metadata, checks package files, verifies hashes, plans staged rollouts, records rollback notes, writes privacy-safe reports, and runs deterministic tests before any real hardware, credentials, network service, or production fleet is involved.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Release mental models and manifests | Explain what must be known before deploying software to devices. |
| 2 | Package integrity and dry-run planning | Check local artifacts, hashes, compatibility, and rollout steps before touching a device. |
| 3 | Rollback, staged rollout, and update risk | Design safer release decisions for disconnected or constrained devices. |
| 4 | Tested release-checklist capstone | Build and test a local release readiness tool. |

## 📚 Lessons

1. `01-device-deployment-mental-models.md`
2. `02-release-manifests-and-version-metadata.md`
3. `03-package-integrity-hashes-and-local-artifacts.md`
4. `04-staged-rollouts-rollback-and-safe-update-plans.md`
5. `05-testing-release-checklists-with-fixtures.md`
6. `06-device-release-checklist-capstone.md`

## 🧪 Capstone

Build a **device release checklist** that can:

- Load a local JSON release manifest.
- Validate version, compatibility, package path, rollout percentage, rollback notes, and safety review fields.
- Reject manifests with live URLs, secrets, exact locations, real device identifiers, or unsafe rollout settings.
- Verify a local package file with SHA-256.
- Produce a dry-run release plan instead of changing devices.
- Write a privacy-safe release report.
- Run deterministic `unittest` checks with local fixtures only.

## 🧼 Quality Gates

- Learner can explain why device deployment requires more caution than updating a normal script.
- Learner can separate metadata validation, artifact integrity, compatibility checks, rollout policy, rollback readiness, and reporting.
- Learner can avoid unsafe patterns such as unbounded rollouts, live shell commands, real credentials, or unverified packages.
- Learner can test release-checklist behavior with local files and fake manifests.
- Learner can describe what real production update systems must add beyond this course simulation.

## 🔗 Core References

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: shutil](https://docs.python.org/3.14/library/shutil.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)

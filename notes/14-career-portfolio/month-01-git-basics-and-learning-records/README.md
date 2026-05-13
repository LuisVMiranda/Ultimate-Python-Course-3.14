# Month 01: Git Basics and Learning Records

## 🎯 Month Goal

By the end of this month, learners can keep a small Python learning project under Git, write useful commits, protect private or generated files, and publish a clear learning log that shows steady progress without exposing secrets or personal data.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Version-control mental models and learning evidence | Explain why Git snapshots matter and design a learning-record habit. |
| 2 | Working tree, staging area, commits, and messages | Make small local commits with readable history. |
| 3 | Privacy boundaries, ignored files, and generated outputs | Keep secrets, personal notes, caches, and build artifacts out of public evidence. |
| 4 | Python-assisted learning log capstone | Generate a safe public learning log from structured local entries. |

## 📚 Lessons

1. `01-learning-records-and-version-control-mental-models.md`
2. `02-git-working-tree-staging-and-commits.md`
3. `03-readable-commit-messages-and-change-notes.md`
4. `04-ignoring-private-and-generated-files.md`
5. `05-local-learning-log-with-python.md`
6. `06-public-learning-log-capstone.md`

## 🧪 Capstone

Build a **public learning log** that can:

- Store fictional learning entries in local JSON.
- Validate that entries have dates, topics, evidence, and next actions.
- Reject private markers such as secrets, passwords, real addresses, and personal identifiers.
- Generate a Markdown log suitable for a portfolio repository.
- Run deterministic tests for clean and blocked entries.

## 🧼 Quality Gates

- The learner can explain repository, working tree, staging area, commit, history, and remote in everyday language.
- The learner can separate public portfolio evidence from private notes.
- The learner can write small, honest commit messages and learning-log entries.
- The learner can use Python 3.14 standard-library tools to validate simple project evidence.
- The learner can describe what Git does not prove: skill, correctness, security, or production readiness by itself.

## 🔗 Core References

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Git Book: Recording Changes to the Repository](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)
- [Git documentation: git-status](https://git-scm.com/docs/git-status)
- [Git documentation: gitignore](https://git-scm.com/docs/gitignore)

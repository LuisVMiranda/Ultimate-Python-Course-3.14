# Month 09: Secrets Management and Permissions

## 🎯 Month Goal

By the end of this month, learners can explain how secrets move through a Python project, prevent accidental leaks, review permission boundaries, and build a **secret leak prevention workflow** that scans approved local files, redacts sensitive values, checks risky permission metadata, and writes a safe review report.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Secrets lifecycle and leak sources | Explain what counts as a secret and where accidental exposure usually happens. |
| 2 | Local leak detection and redaction | Scan approved fixtures with size limits, allowlisted extensions, and redacted evidence. |
| 3 | Environment variables and permissions | Review runtime configuration, file modes, ownership hints, and least-privilege habits. |
| 4 | Rotation, handoff, tests, and capstone | Produce a secret leak prevention report with deterministic tests and safe remediation notes. |

## 📚 Lessons

1. `01-secrets-lifecycle-and-defensive-scope.md`
2. `02-local-secret-leak-detection-with-safe-boundaries.md`
3. `03-environment-variables-and-secret-provider-boundaries.md`
4. `04-permissions-least-privilege-and-file-mode-review.md`
5. `05-redaction-rotation-and-incident-handoff.md`
6. `06-secret-leak-prevention-workflow-capstone.md`

## 🧪 Capstone

Build a **secret leak prevention workflow** command-line tool that can:

- Read only approved local files inside a training workspace.
- Enforce extension allowlists, file-size limits, and directory-skip rules before scanning.
- Detect likely secret patterns without exposing raw values in reports.
- Review file permission metadata from local fixtures.
- Classify findings by confidence, severity, owner, and recommended next step.
- Generate JSON and Markdown handoff reports.
- Include `unittest` coverage for boundary checks, detection, redaction, permission review, sorting, and report output.

## 🧼 Quality Gates

- Learner can distinguish defensive secret handling from credential theft, unauthorized access, or live-system probing.
- Learner never prints raw credentials, tokens, private keys, passwords, or authorization headers.
- Learner explains creation, storage, use, rotation, revocation, and expiration in beginner-friendly language.
- Learner uses least privilege for people, files, processes, service accounts, and automation tokens.
- Learner tests leak-prevention logic with deterministic local fixtures instead of real secrets.

## 🔗 Core References

- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `getpass`](https://docs.python.org/3.14/library/getpass.html)
- [Python 3.14 `stat`](https://docs.python.org/3.14/library/stat.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP Least Privilege Principle](https://owasp.org/www-community/controls/Least_Privilege_Principle)

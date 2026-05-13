# Month 11: Security Hardening for Automation

## 🎯 Month Goal

By the end of this month, you will be able to review Python automation for common security weaknesses, reduce permissions, protect secrets, avoid unsafe shell and filesystem behavior, review dependency trust, and produce a least-privilege report that another operator can inspect.

Months 01 through 10 taught runtime context, configuration, filesystems, containers, CI/CD, cloud inventories, dry-run infrastructure changes, observability, release support, and incident support. Month 11 turns those skills into defensive hardening habits before the DevOps portfolio capstone.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Threat models and hardening mindset | Identify automation surfaces, assets, actions, and failure modes. |
| 2 | Secrets, commands, and filesystem boundaries | Redact sensitive values and reject unsafe command or path plans. |
| 3 | Dependency trust and permissions | Review pinned dependencies, role actions, scopes, and audit evidence. |
| 4 | Least-privilege review capstone | Build and test a local hardening report generator. |

## Lessons

1. `01-security-hardening-mental-models-and-threat-boundaries.md`
2. `02-secrets-credentials-and-redaction-habits.md`
3. `03-shell-filesystem-and-input-boundaries.md`
4. `04-dependency-trust-and-supply-chain-checks.md`
5. `05-permissions-policy-and-audit-evidence.md`
6. `06-least-privilege-review-capstone.md`

## Capstone

Build a least-privilege review tool. The project will:

- read a local automation review folder;
- inspect a fake environment file, command-plan JSON, dependency list, and role-policy JSON;
- flag secrets, broad permissions, unpinned dependencies, unsafe command plans, and missing evidence;
- write a deterministic Markdown report and JSON findings file;
- keep all checks local, bounded, and defensive;
- include tests for redaction, command rejection, dependency review, permission review, and report output.

## Quality Gates

- Learner can explain threat modeling in plain language.
- Learner can identify where secrets, shell commands, files, dependencies, and permissions create risk.
- Learner can prefer least privilege over broad convenience.
- Learner can produce reviewable evidence without leaking sensitive values.
- Learner can test hardening checks with fake local fixtures.

## 🔗 Core References

- [Official Python 3.14 documentation: subprocess](https://docs.python.org/3.14/library/subprocess.html)
- [Official Python 3.14 documentation: secrets](https://docs.python.org/3.14/library/secrets.html)
- [Official Python 3.14 documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

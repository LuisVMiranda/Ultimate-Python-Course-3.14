# Month 10: Remote Configuration

## 🎯 Month Goal

This month teaches learners how device behavior can be changed through configuration without rewriting the device program every time. By the end, learners can design a simulation-only configurable device workflow that validates incoming configuration, applies safe defaults, checks version changes, rejects unsafe updates, rolls back to a known-good policy, writes privacy-safe reports, and runs deterministic tests without real hardware or live network access.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Remote configuration mental models | Explain why configuration is powerful and risky. |
| 2 | Validation, defaults, and policy boundaries | Convert untrusted config dictionaries into safe device policy objects. |
| 3 | Versioning, polling, trust, and rollback | Apply updates carefully without busy polling or unsafe changes. |
| 4 | Tested configurable-device capstone | Build and test a local configurable device workflow. |

## 📚 Lessons

1. `01-remote-configuration-mental-models.md`
2. `02-validating-config-schemas-and-safe-defaults.md`
3. `03-versioning-polling-and-rollback-plans.md`
4. `04-config-trust-privacy-and-misuse-boundaries.md`
5. `05-testing-configurable-devices-with-fake-sources.md`
6. `06-configurable-device-workflow-capstone.md`

## 🧪 Capstone

Build a **configurable device workflow** that can:

- Load simulated remote configuration packages from local data.
- Validate required fields, types, ranges, versions, and feature flags.
- Reject unsafe values before they change device-like behavior.
- Verify a teaching HMAC signature for integrity in local examples.
- Apply updates only when they are newer and valid.
- Roll back to a known-good default when updates are bad or unavailable.
- Produce privacy-safe reports without real broker URLs, device IDs, credentials, IP addresses, shell commands, or hardware access.
- Run deterministic `unittest` checks with fake config sources.

## 🧼 Quality Gates

- Learner can explain why remote configuration is not the same as remote code execution.
- Learner can separate loading, validation, trust checks, application, rollback, and reporting.
- Learner can avoid busy polling by using explicit intervals and fake clocks in tests.
- Learner can write tests for bad schemas, unsafe ranges, stale versions, failed trust checks, and rollback behavior.
- Learner can explain what must be reviewed before using real config servers, credentials, fleets, or actuators.

## 🔗 Core References

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

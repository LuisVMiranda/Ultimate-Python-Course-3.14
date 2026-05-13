# Month 06: Logging, Retries, and Idempotency

## 🎯 Month Goal

Build automation that explains what happened, handles temporary failures without creating duplicate side effects, and checks whether backups are complete enough to trust.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Logging mental models and structured events | Record useful, private-safe run evidence. |
| 2 | Retry policies and failure classification | Retry only failures that are likely to recover. |
| 3 | Idempotency, fingerprints, and manifests | Make scripts safe to rerun after interruption. |
| 4 | Reliable backup checker capstone | Compare source files with backup files and produce reviewable reports. |

## 📚 Lessons

1. `01-logging-mental-models-events-and-levels.md`
2. `02-structured-logs-redaction-and-run-reports.md`
3. `03-retry-policies-backoff-and-temporary-failures.md`
4. `04-idempotency-fingerprints-and-run-manifests.md`
5. `05-testing-reliability-logs-retries-and-reruns.md`
6. `06-reliable-backup-checker-capstone.md`

## 🧪 Capstone

Create a reliable backup checker that scans a source folder and a backup folder, compares file fingerprints, flags missing or stale backup files, writes a Markdown report, writes a JSON manifest, and records private-safe logs. The checker does not delete or overwrite files; it gives humans clear evidence before they take action.

## 🧼 Quality Gates

- Learner can choose useful log levels without leaking secrets or raw private paths.
- Learner can classify transient failures separately from permanent failures.
- Learner can use fingerprints and manifests to make reruns predictable.
- Learner can test retry behavior without waiting on real time or real external services.
- Learner can produce backup evidence that is useful for operations review.

## 🔗 Core References

- [Official Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 Logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

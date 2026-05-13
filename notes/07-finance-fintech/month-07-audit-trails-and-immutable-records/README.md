# Month 07: Audit Trails And Immutable Records

## 🎯 Month Goal

By the end of this month, you will be able to build a change-tracked ledger that records fictional financial events as append-only records, links them with hashes, replays them into balances, and writes privacy-aware audit reports without claiming that the tool is a legal, banking, tax, or compliance system.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Audit trail mental models | Explain events, corrections, immutability, and evidence boundaries. |
| 2 | Immutable ledger records | Model validated transaction and adjustment events with `Decimal`. |
| 3 | Tamper-evident chains | Use canonical JSON and SHA-256 hashes to detect changed records. |
| 4 | Replay and reporting capstone | Ship a deterministic change-tracked ledger with tests and minimized reports. |

## Lessons

1. `01-audit-trails-mental-models-and-boundaries.md`
2. `02-immutable-transaction-events-and-ledger-entries.md`
3. `03-hash-chains-and-tamper-evident-records.md`
4. `04-append-only-jsonl-storage-and-replay.md`
5. `05-audit-reports-privacy-and-tests.md`
6. `06-change-tracked-ledger-capstone.md`

## Capstone

Build a change-tracked ledger CLI that reads fictional event JSONL, validates each event, checks a tamper-evident hash chain, replays active balances, records corrections as new events, and writes a minimized audit report with clear educational limits.

## Quality Gates

- Learner can explain that immutable records mean "append corrections" rather than "edit history."
- Learner can validate financial event fields before recording or replaying them.
- Learner can describe what a hash chain can and cannot prove.
- Learner can replay an append-only event log into current balances.
- Learner can test auditability, privacy minimization, and tamper detection with deterministic fixtures.

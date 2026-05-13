# Month 08: Fraud-Signal Thinking

## 🎯 Month Goal

By the end of this month, you will be able to build a local suspicious-transaction flagging tool that reads fictional financial records, validates the data, applies explainable review rules, writes privacy-aware reports, and treats every result as a review signal rather than an accusation or regulated fraud decision.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Fraud-signal mental models | Explain flags, false positives, thresholds, and review boundaries. |
| 2 | Transaction features | Normalize fictional rows into review-friendly fields. |
| 3 | Explainable rules | Build deterministic rules with reason codes and severity. |
| 4 | Testing and reporting capstone | Ship a bounded CLI with tests and minimized outputs. |

## Lessons

1. `01-fraud-signals-false-positives-and-boundaries.md`
2. `02-transaction-features-and-review-windows.md`
3. `03-explainable-rule-engine-and-reason-codes.md`
4. `04-privacy-aware-review-queues-and-reports.md`
5. `05-testing-flagging-logic-and-edge-cases.md`
6. `06-suspicious-transaction-flags-capstone.md`

## Capstone

Build a suspicious transaction flagging CLI that reads fictional local CSV transactions, validates required fields, computes bounded review features, applies explainable rules, writes a minimized JSON review report, and includes deterministic tests for false-positive boundaries.

## Quality Gates

- Learner can explain that a flag is a prompt for human review, not proof of fraud.
- Learner can validate transaction rows before calculating signals.
- Learner can write rules with reason codes, thresholds, and clear severity.
- Learner can minimize sensitive financial details in review reports.
- Learner can test suspicious-transaction logic with deterministic local fixtures.

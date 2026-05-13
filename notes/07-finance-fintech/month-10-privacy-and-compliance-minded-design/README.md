# Month 10: Privacy and Compliance-Minded Design

## 🎯 Month Goal

By the end of this month, learners can design small finance data tools that collect less data, protect sensitive fields, keep retention decisions visible, and produce review-ready evidence without pretending to provide legal, banking, tax, or investment advice.

This month treats privacy as an engineering habit. Learners will not memorize regulations. They will learn how to build systems that make privacy questions easier to answer: what data exists, why it exists, who receives it, how long it stays, and what leaves the local workspace.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Sensitive financial data and inventories | Learner can identify fields, purposes, and privacy risk. |
| 2 | Data minimization and purpose limits | Learner can design report schemas that exclude unnecessary data. |
| 3 | Redaction, pseudonymization, and retention | Learner can protect samples and plan dry-run retention actions. |
| 4 | Testing and capstone review evidence | Learner can build a data minimization review tool with deterministic tests. |

## Lessons

1. `01-privacy-mental-models-and-sensitive-financial-fields.md`
2. `02-data-minimization-purpose-limits-and-report-schemas.md`
3. `03-redaction-pseudonymization-and-safe-samples.md`
4. `04-retention-dry-runs-and-deletion-boundaries.md`
5. `05-testing-privacy-controls-and-review-evidence.md`
6. `06-data-minimization-review-capstone.md`

## Capstone

Build a local data minimization review tool for fictional finance CSV files. The tool inventories fields, classifies sensitivity, validates a purpose-limited export schema, creates a redacted sample, produces a dry-run retention plan, and writes a JSON evidence report.

## Quality Gates

- Learner can explain why privacy is an engineering design constraint, not only a legal department topic.
- Learner can identify direct identifiers, financial-sensitive fields, operational metadata, and derived signals.
- Learner can reduce report schemas to only fields needed for an approved purpose.
- Learner can distinguish redaction, masking, pseudonymization, and anonymization.
- Learner can write deterministic tests for minimization, redaction, retention, and report evidence.
- Learner can frame outputs as review evidence, not compliance certification or financial advice.

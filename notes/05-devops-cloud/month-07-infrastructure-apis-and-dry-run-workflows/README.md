# Month 07: Infrastructure APIs And Dry-Run Workflows

## 🎯 Month Goal

By the end of this month, you will be able to design Python automation that plans infrastructure changes before applying them, validates mutation scope, requires explicit approval, records reviewable evidence, and tests update behavior with fake provider clients.

Months 01 through 06 taught runtime context, configuration, filesystem safety, containers, CI quality gates, and cloud SDK inventory. Month 07 moves from read-only inspection into controlled changes while keeping every example safe to run locally.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Infrastructure mutation mental models | Explain why updates need plan, approval, and audit evidence. |
| 2 | Dry-run plan design | Build reviewable tag-change plans without changing resources. |
| 3 | Fake provider clients and idempotency | Test apply behavior without real credentials or cloud accounts. |
| 4 | Safe resource tagger capstone | Build and test a dry-run-first resource tagger toolkit. |

## Lessons

1. `01-infrastructure-apis-and-mutation-boundaries.md`
2. `02-building-reviewable-dry-run-plans.md`
3. `03-approval-gates-idempotency-and-apply-mode.md`
4. `04-batches-rate-limits-and-partial-failure-handling.md`
5. `05-audit-evidence-and-operator-handoff.md`
6. `06-safe-resource-tagger-capstone.md`

## Capstone

Build a safe resource tagger. The project will:

- represent desired tag changes as structured requests;
- reject broad or unsafe mutation scope;
- produce a dry-run plan before applying anything;
- require an explicit approval token for apply mode;
- use fake provider clients instead of real cloud credentials;
- process updates in bounded batches;
- write JSON and text evidence for operator handoff;
- test dry-run, idempotency, approval, batching, and partial-failure behavior.

## Quality Gates

- Learner can explain why infrastructure automation should plan before apply.
- Learner can separate read-only inventory, change planning, and mutation calls.
- Learner can require explicit approval for apply mode.
- Learner can design idempotent tag updates.
- Learner can handle partial failures without hiding them.
- Learner can produce evidence that a teammate can review before trusting the automation.

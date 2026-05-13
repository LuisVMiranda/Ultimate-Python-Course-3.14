# Month 09: Deployment Scripts And Rollback Thinking

## 🎯 Month Goal

By the end of this month, you will be able to design a cautious release workflow, turn deployment decisions into reviewable plans, run fake health gates before promotion, record rollback evidence, and build a small release helper CLI that never deploys to real infrastructure during practice.

Months 01 through 08 taught runtime context, configuration, filesystem safety, containers, CI/CD, cloud inventory, dry-run infrastructure changes, and observability. Month 09 combines those habits into deployment support: the discipline of changing production in a way that can be reviewed, measured, paused, and reversed.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Deployment mental models | Explain release risk, blast radius, promotion, rollback, and deployment evidence. |
| 2 | Release plans and approval gates | Build a plan object that separates preview, approval, and apply decisions. |
| 3 | Health checks and rollback records | Evaluate fake service checks and keep rollback instructions tied to artifacts. |
| 4 | Release helper CLI capstone | Build and test a local CLI that produces release plans, evidence, and rollback notes. |

## Lessons

1. `01-deployment-mental-models-release-risk-and-rollback.md`
2. `02-release-plans-environments-and-approval-gates.md`
3. `03-health-checks-smoke-tests-and-timeouts-before-traffic.md`
4. `04-rollback-records-artifacts-and-audit-evidence.md`
5. `05-building-a-release-helper-cli.md`
6. `06-release-helper-cli-capstone.md`

## Capstone

Build a release helper CLI. The project will:

- accept a service name, version, target environment, and approval token;
- produce a dry-run deployment plan by default;
- refuse production apply mode without explicit approval;
- run fake smoke-test and health-gate checks;
- write JSON release evidence and Markdown rollback notes;
- classify release status as `planned`, `ready`, `blocked`, or `rolled_back`;
- test plan validation, approval rules, health gates, evidence output, and rollback behavior.

## Quality Gates

- Learner can explain why deployment scripts must be reviewable before they mutate infrastructure.
- Learner can separate artifact version, target environment, approval, health gate, and rollback policy.
- Learner can avoid leaking credentials, hostnames, or private deployment details in generated evidence.
- Learner can design a release helper that defaults to dry-run behavior and bounded checks.
- Learner can test deployment logic with fake targets instead of real production systems.


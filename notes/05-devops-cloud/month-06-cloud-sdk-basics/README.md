# Month 06: Cloud SDK Basics

## 🎯 Month Goal

By the end of this month, you will be able to explain how Python talks to cloud APIs through SDK clients, handle credentials and regions safely, collect paginated resource data, and build a tested cloud inventory reporter without needing access to a real cloud account.

Months 01 through 05 taught runtime context, configuration, filesystem safety, containers, and CI quality gates. Month 06 moves those habits into cloud automation while keeping examples fake-client-based, least-privilege-minded, and safe to run locally.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Cloud SDK mental models | Explain accounts, regions, credentials, clients, APIs, and resources. |
| 2 | Safe client configuration | Redact credentials, validate regions, and separate configuration from logic. |
| 3 | Pagination and reports | Collect resource pages into stable inventory records. |
| 4 | Inventory capstone | Build and test a cloud resource inventory CLI with fake cloud clients. |

## Lessons

1. `01-cloud-accounts-regions-apis-and-sdk-clients.md`
2. `02-credentials-regions-and-least-privilege-configuration.md`
3. `03-pagination-rate-limits-and-resilient-api-calls.md`
4. `04-resource-inventory-report-contracts.md`
5. `05-testing-cloud-automation-with-fake-clients.md`
6. `06-cloud-resource-inventory-capstone.md`

## Capstone

Build a cloud resource inventory reporter. The project will:

- read a safe inventory configuration;
- use fake cloud clients instead of real credentials;
- collect resource pages with explicit limits;
- normalize records into a stable report contract;
- redact account-like and credential-like values in summaries;
- write relative-path handoff evidence;
- test pagination, report shape, and safety checks.

## Quality Gates

- Learner can explain why SDKs are wrappers around cloud API calls.
- Learner can separate credentials, account IDs, regions, and resource filters.
- Learner can avoid logging secrets or full private identifiers.
- Learner can process paginated responses without unbounded loops.
- Learner can test cloud automation without touching production resources.
- Learner can produce inventory evidence that a teammate can review.

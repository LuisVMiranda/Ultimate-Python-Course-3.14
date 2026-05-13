# Month 08: Testing Web Apps and API Contracts

## 🎯 Month Goal

Build a tested API suite that protects web behavior as a contract: routes, methods, status codes, JSON payloads, headers, validation errors, database changes, sessions, and security-sensitive regressions.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Web test strategy and testable boundaries | Explain what belongs in unit, integration, and contract tests. |
| 2 | Request and response test fixtures | Test handlers without starting a live server. |
| 3 | API contract checks | Verify status codes, JSON shapes, headers, and error formats. |
| 4 | Workflow, security, and capstone tests | Protect validation, privacy, database, and session behavior with a tested API suite. |

## Lessons

1. `01-web-testing-strategy-and-contracts.md`
2. `02-request-response-fixtures.md`
3. `03-api-contract-tests-for-json-and-errors.md`
4. `04-validation-security-and-regression-tests.md`
5. `05-database-session-and-workflow-tests.md`
6. `06-tested-api-suite-capstone.md`

## Capstone

Create a tested API suite for a small issue tracker API. The project includes route handlers, request/response objects, validation helpers, an SQLite repository, signed session checks, and a contract test suite that proves stable behavior without using a real network or production database.

The capstone intentionally stays standard-library-first. Production web teams often add framework test clients, OpenAPI validation, CI matrices, coverage gates, browser tests, property-based tests, and security scanners, but the core habit is the same: test the behavior that callers depend on.

## Quality Gates

- Learner can distinguish unit tests, integration tests, contract tests, regression tests, and end-to-end tests.
- Learner can test route handlers using fake request and response objects.
- Learner can assert stable API response shapes instead of brittle JSON strings.
- Learner can write tests for validation, privacy, authorization, and unsafe input.
- Learner can test database-backed and session-backed workflows with temporary state.
- Learner can run a focused web test suite with Python 3.14 `unittest` discovery.

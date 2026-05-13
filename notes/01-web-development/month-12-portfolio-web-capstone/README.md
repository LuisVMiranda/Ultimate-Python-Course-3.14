# Month 12: Portfolio Web Capstone

## 🎯 Month Goal

Build a production-style backend project that can be shown in a portfolio without pretending it is production infrastructure.

By the end of this month, learners should be able to scope a credible backend capstone, design clear module boundaries, store data safely, expose a small HTTP interface, add useful logs and configuration, prove behavior with tests, and write a portfolio handoff that explains both strengths and limits.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Scope, architecture, and data model | A realistic project brief, module layout, schema plan, and risk list. |
| 2 | HTTP interface and service boundaries | Request handlers that call small service functions instead of hiding logic in routes. |
| 3 | Observability, configuration, and quality gates | Logs, runtime settings, smoke checks, and test evidence. |
| 4 | Portfolio packaging and handoff | README, architecture notes, security caveats, and a professional demo plan. |

## Lessons

1. `01-capstone-scope-and-architecture.md`
2. `02-domain-model-data-and-migrations.md`
3. `03-http-interface-and-service-boundaries.md`
4. `04-observability-configuration-and-release-readiness.md`
5. `05-capstone-test-plan-and-quality-gates.md`
6. `06-portfolio-presentation-and-production-handoff.md`

## Capstone

Create a small production-style backend project such as a job tracker API, issue tracker, team knowledge base, client intake system, or private task dashboard. The project should demonstrate real backend habits: validation, persistence, authentication-aware boundaries, authorization checks where relevant, logs, configuration, tests, release notes, and honest production caveats.

The month remains standard-library-first so learners can explain the moving parts. A real deployed version would normally use a framework, managed database, HTTPS termination, secret management, dependency scanning, monitoring, backups, and a production WSGI or ASGI server.

## Quality Gates

- Learner can explain the capstone's user, workflow, data, and risks.
- Learner can separate HTTP handling, validation, service logic, and storage.
- Learner can design a small schema with constraints and migrations.
- Learner can write tests for happy paths, edge cases, security boundaries, and regressions.
- Learner can provide logs, configuration, and release evidence.
- Learner can present the project honestly as portfolio evidence.

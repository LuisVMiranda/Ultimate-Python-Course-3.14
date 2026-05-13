# Month 09: Deployment, Environment Config, and Logging

## 🎯 Month Goal

Prepare a small Python web service for a realistic deployment workflow: environment-based configuration, safe secret handling, structured logging, health checks, startup validation, release checklists, and local deployment verification.

This month does not pretend that the standard library is a complete production web stack. It teaches the operational habits that professional frameworks and platforms expect you to understand.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Deployment mental models and runtime contracts | Explain what changes when code leaves a laptop. |
| 2 | Environment configuration and secrets | Load settings safely without hard-coding secrets. |
| 3 | Logging, errors, and health checks | Produce useful logs and expose honest service status. |
| 4 | Release validation and capstone deployment package | Validate a deployable web service before handing it off. |

## Lessons

1. `01-deployment-mental-models-and-runtime-contracts.md`
2. `02-environment-configuration-and-secrets-boundaries.md`
3. `03-production-logging-and-error-reporting.md`
4. `04-health-checks-startup-and-shutdown.md`
5. `05-release-checklists-and-local-deploy-validation.md`
6. `06-deployable-web-service-capstone.md`

## Capstone

Build a deployable status API service with explicit configuration, safe startup checks, JSON logs, `/health/live`, `/health/ready`, graceful shutdown behavior, and a local release validation command.

The capstone remains standard-library-first so learners can see the moving parts. In real jobs, this same design is usually implemented through a framework, a production WSGI or ASGI server, a secrets manager, a logging pipeline, a reverse proxy, and a CI/CD platform.

## Quality Gates

- Learner can explain the difference between local execution and deployment.
- Learner can identify runtime contracts: port, host, environment, secrets, logs, storage, and health endpoints.
- Learner can load configuration from environment variables and TOML defaults without leaking secrets.
- Learner can produce structured logs that help debugging without exposing private data.
- Learner can separate liveness from readiness checks.
- Learner can run local validation before calling a service deployable.

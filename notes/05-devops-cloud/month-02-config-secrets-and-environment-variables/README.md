# Month 02: Config, Secrets, And Environment Variables

## 🎯 Month Goal

By the end of this month, you will be able to start a small Python service from configuration without hard-coding environment-specific values, leaking secrets, or hiding startup failures.

Month 01 taught learners how to inspect the runtime. Month 02 teaches them how to control that runtime through explicit configuration.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Configuration mental models | Separate code, settings, and secrets. |
| 2 | Environment variables and config files | Read selected values safely from the process environment and simple files. |
| 3 | Validation and startup checks | Fail fast with clear errors instead of starting in a broken state. |
| 4 | Config-safe service starter capstone | Build and test a startup helper that redacts secrets and reports readiness. |

## Lessons

1. `01-configuration-as-a-runtime-contract.md`
2. `02-reading-environment-variables-without-leaking-secrets.md`
3. `03-config-files-with-toml-and-ini.md`
4. `04-validation-defaults-and-fail-fast-startup.md`
5. `05-secret-providers-and-rotation-friendly-design.md`
6. `06-config-safe-service-starter-capstone.md`

## Capstone

Build a config-safe service starter for a small internal API. The tool will:

- combine defaults, config-file values, and environment overrides;
- require important settings before startup;
- load secrets through an injected provider rather than hard-coded strings;
- redact sensitive fields in logs and reports;
- produce a startup readiness report;
- avoid real networking or cloud calls;
- include tests for precedence, validation, redaction, and fake service startup.

## Quality Gates

- Learner can explain why configuration is not the same thing as business logic.
- Learner can read environment variables without dumping the whole process environment.
- Learner can decide when to use defaults, config files, environment variables, and secrets.
- Learner can validate configuration before a service starts.
- Learner can design secret access so rotation is possible.
- Learner can test startup behavior with fake providers and no real credentials.

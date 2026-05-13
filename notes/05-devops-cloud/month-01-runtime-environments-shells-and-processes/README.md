# Month 01: Runtime Environments, Shells, And Processes

## 🎯 Month Goal

By the end of this month, you will be able to explain where a Python program is running, what interpreter started it, which operating-system context surrounds it, and how to build a small diagnostic CLI that reports useful facts without leaking secrets.

This month starts the DevOps and Cloud realm from the ground level: before cloud APIs, containers, CI/CD, or deployment scripts, a professional must understand the runtime environment.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Runtime context and interpreter facts | Read Python, platform, and virtual-environment information. |
| 2 | Shells, paths, and environment variables | Explain working directories, PATH lookup, and safe redaction. |
| 3 | Processes and command boundaries | Run controlled checks with timeouts, exit-code handling, and no arbitrary shell input. |
| 4 | Diagnostic CLI capstone | Build and test an environment diagnostic CLI with JSON output. |

## Lessons

1. `01-runtime-environments-and-devops-mental-models.md`
2. `02-interpreters-virtual-environments-and-python-startup.md`
3. `03-shells-working-directories-and-operating-system-context.md`
4. `04-processes-exit-codes-and-safe-command-checks.md`
5. `05-building-an-environment-diagnostic-cli.md`
6. `06-environment-diagnostic-cli-capstone.md`

## Capstone

Build an environment diagnostic CLI for a support engineer. The tool will:

- collect Python interpreter, version, executable, and virtual-environment facts;
- collect operating-system, shell, working-directory, and selected environment-variable facts;
- redact sensitive environment-variable values;
- run only allowlisted diagnostic process checks;
- use timeouts and bounded output capture;
- produce human-readable and JSON reports;
- include tests for redaction, process result classification, and report shape.

## Quality Gates

- Learner can explain the difference between Python runtime facts and operating-system facts.
- Learner can inspect environment variables without printing secrets.
- Learner can describe why `shell=True` and user-built command strings are risky.
- Learner can handle exit codes, timeouts, and missing tools intentionally.
- Learner can build a diagnostic CLI that is useful for support without exposing private data.
- Learner can test diagnostic behavior without depending on a fragile machine setup.

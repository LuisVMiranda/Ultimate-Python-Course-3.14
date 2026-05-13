# Month 08: Logs, Metrics, And Health Checks

## 🎯 Month Goal

By the end of this month, you will be able to collect basic service signals, redact sensitive log data, summarize incidents from structured logs, calculate useful health metrics, define health-check contracts, and build a small service health dashboard from local evidence.

Months 01 through 07 taught runtime context, configuration, filesystem safety, containers, CI/CD, cloud SDK inventory, and dry-run infrastructure changes. Month 08 adds observability: the habit of making software explain what it is doing before, during, and after something goes wrong.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Observability mental models | Explain the difference between logs, metrics, traces, and health checks. |
| 2 | Structured logging and redaction | Create JSON log events that are useful without leaking secrets. |
| 3 | Metrics and health contracts | Calculate latency, error-rate, and availability summaries from small data sets. |
| 4 | Service health dashboard capstone | Build and test a local dashboard report from log and probe fixtures. |

## Lessons

1. `01-observability-mental-models-logs-metrics-health.md`
2. `02-structured-logging-and-redaction.md`
3. `03-reading-service-logs-and-summarizing-incidents.md`
4. `04-metrics-counters-latency-and-error-rates.md`
5. `05-health-checks-slos-and-dashboard-contracts.md`
6. `06-service-health-dashboard-capstone.md`

## Capstone

Build a service health dashboard generator. The project will:

- read local JSON Lines service logs;
- redact sensitive fields before writing reports;
- summarize request counts, error rates, and slow operations;
- evaluate health-check probe results;
- classify overall service status as healthy, degraded, or unhealthy;
- write JSON and Markdown dashboard artifacts;
- test parser behavior, redaction, metric calculations, and status rules.

## Quality Gates

- Learner can explain why logs, metrics, and health checks answer different operational questions.
- Learner can create structured log events without exposing tokens, passwords, or private identifiers.
- Learner can calculate basic latency and error-rate summaries from local data.
- Learner can design a health-check payload that separates liveness, readiness, and dependency status.
- Learner can produce a dashboard artifact that a teammate can review during incident support.

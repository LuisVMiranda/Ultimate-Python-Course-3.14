# Cloud Operations Report: orders-api

- Environment: `staging`
- Status: `unhealthy`
- Resources reviewed: `2`
- Findings: `2`

## Findings
| Severity | Category | Message | Evidence |
|---|---|---|---|
| medium | inventory | public resource needs review | load-balancer |
| high | health | health check failed | worker-heartbeat |

## Portfolio Note
This toolkit uses local fixtures only. It does not authenticate to cloud accounts or mutate infrastructure.

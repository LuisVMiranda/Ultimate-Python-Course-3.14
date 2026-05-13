# Connected Monitoring System Report

Simulation boundary: local fake readings only; no hardware, broker, cloud, credentials, or real alerts.

## Summary
- ok: 1
- stale: 1
- unknown: 1
- warning: 1
- rejected readings: 2

## Attention Needed
- freezer-demo: stale - latest reading is 46.0s old
- pump-demo: warning - battery is below 20 percent
- greenhouse-b: unknown - no accepted readings

## Rejection Reasons
- label contains sensitive-looking detail: 1
- temperature outside teaching sensor range: 1

## Production Gaps
- add authenticated transport, device identity, secure storage, alert delivery, audit logs, staged rollout, and hardware safety review

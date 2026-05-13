# Month 11: Deployment, Monitoring, Privacy, And Failure Modes

## 🎯 Month Goal

By the end of this month, you will be able to design a small safe inference service boundary, validate requests and responses, record privacy-preserving monitoring data, plan latency and capacity limits, handle failures honestly, and describe what must be true before an AI prototype becomes a production-facing feature.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Inference boundaries and request contracts | Define what a service accepts, returns, and refuses |
| 2 | Privacy, secrets, logs, and monitoring records | Observe behavior without storing raw sensitive content |
| 3 | Failure modes, fallback policy, and regression checks | Treat bad inputs, weak confidence, and service errors as normal cases |
| 4 | Latency, capacity, rollout readiness, and capstone | Deliver a safe inference service design with measurable limits |

## Lessons

1. `01-from-model-prototype-to-inference-service.md`
2. `02-request-response-contracts-and-validation.md`
3. `03-monitoring-privacy-and-safe-logs.md`
4. `04-failure-modes-fallbacks-and-human-review.md`
5. `05-latency-capacity-caching-and-service-limits.md`
6. `06-safe-inference-service-design-capstone.md`

## Capstone

Design a safe inference service for a support-ticket classifier. The service must validate input, redact sensitive text before monitoring, call a replaceable model boundary, return structured predictions, route risky cases to human review, track latency and failure status, avoid raw private logs, and document production gaps. The capstone remains local and deterministic so learners can test the service design without credentials or infrastructure.

## Quality Gates

- Learner can explain the difference between a trained model and an inference service.
- Learner can define request and response contracts with validation rules.
- Learner can record useful monitoring data without raw private text.
- Learner can identify failure modes and choose safe fallbacks.
- Learner can discuss latency, caching, capacity, and rollout limits without pretending a classroom prototype is production-ready.

# Health Checks, Smoke Tests, And Timeouts Before Traffic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a smoke test and a health gate.
- Model service checks without calling real production endpoints.
- Use timeout budgets to keep release automation bounded.
- Classify deployment readiness from fake check results.

## 🧠 Layman Explanation

A smoke test is like turning on a newly repaired machine for a few seconds to see if smoke comes out. It does not prove everything is perfect. It proves the most obvious things are not broken.

> Key mental model: a health gate should be small enough to run quickly and meaningful enough to stop a bad release.

Before sending user traffic to a new version, release tooling should check basic signals: can the service start, answer a simple request, reach required dependencies, and report the expected version?

## 🌍 Why This Matters

Deployment failures become expensive when automation promotes a release before checking it. A missing environment variable, broken startup command, wrong version, or failing dependency can be caught quickly if the script asks the right questions.

This lesson uses fake probe results. That keeps practice safe and testable while preserving the operational thinking used by real health checks.

## 📚 Concept Walkthrough

| Check Type | Question It Answers | Release Decision |
|---|---|---|
| Startup check | Did the process start? | Block if false |
| Version check | Is the expected artifact running? | Block if mismatched |
| Readiness check | Can the service handle traffic? | Block production promotion if false |
| Dependency check | Are required dependencies reachable? | Degrade or block depending on service |
| Smoke test | Does a tiny real workflow work? | Block if the critical path fails |

Timeouts matter because release scripts often run during incidents. A blocked check should fail cleanly instead of hanging forever.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ProbeResult:
    name: str
    ok: bool
    elapsed_seconds: float
    detail: str


def evaluate_health_gate(results: list[ProbeResult], timeout_budget: float) -> str:
    if not results:
        return "blocked:no checks ran"

    slow = [result.name for result in results if result.elapsed_seconds > timeout_budget]
    failed = [result.name for result in results if not result.ok]

    if slow:
        return "blocked:timeout " + ",".join(sorted(slow))
    if failed:
        return "blocked:failed " + ",".join(sorted(failed))
    return "ready"


checks = [
    ProbeResult("startup", True, 0.2, "process responded"),
    ProbeResult("version", True, 0.1, "2026.05.04"),
    ProbeResult("readiness", False, 0.3, "database unavailable"),
]

print(evaluate_health_gate(checks, timeout_budget=1.0))
```

The gate returns a simple status string. A larger program could turn this into JSON evidence, but the decision remains easy to test.

## ⚠️ Common Mistakes

- Running no checks and assuming success because a command exited with `0`.
- Making health gates so broad that they become slow integration-test suites.
- Ignoring version mismatches after deployment.
- Treating timeout as success because the service did not explicitly fail.
- Logging full dependency URLs, credentials, or private hostnames in check details.

## 💡 Reminder

A smoke test is a tripwire, not a complete quality strategy. It catches obvious deployment breakage quickly.

## 🧼 Clean-Code Lens

- Represent check results as data before deciding status.
- Keep the health gate deterministic for tests.
- Use small status vocabularies like `ready`, `blocked`, and `degraded`.
- Keep timeout budgets explicit and visible.
- Redact private endpoint details before writing evidence.

## 🧪 Practice Tasks

1. Add a `required` field to `ProbeResult` so optional dependency failures can produce `degraded`.
2. Write a check list where one probe is slow and one probe fails. Decide which message should win.
3. Add a version mismatch check that compares expected and observed versions.
4. Explain why health checks should not require administrator credentials.

## ✅ Knowledge Check

1. What is the difference between a smoke test and a full regression suite?
2. Why should a release helper block on timeout?
3. What does a version check protect against?
4. Why are fake probe results useful in beginner tests?
5. What sensitive details should health evidence avoid storing?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: fast tripwire, bounded timeout, expected version
  CONSIDER: fake probes, deterministic tests, redacted evidence
  WATCH: endpoint secrets and private hostnames
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: time](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Google SRE Book: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/)

## 🧭 Takeaways

- Health gates protect users before traffic reaches a risky version.
- Timeouts are part of release safety.
- Fake checks let you test release decisions without touching production.


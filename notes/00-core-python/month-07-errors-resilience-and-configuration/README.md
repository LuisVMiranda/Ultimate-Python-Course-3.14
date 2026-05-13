# Month 07: Errors, Resilience, Configuration, and Recovery

## 🎯 Month Goal

By the end of this month, learners should be able to design Python programs that fail clearly, recover when recovery is safe, load configuration without leaking secrets, use timeouts and limited retries, and preserve useful evidence for debugging. The month builds toward a **robust API data fetcher** that reads safe configuration, fetches JSON with timeouts, retries only transient failures, caches the last good response, and reports failures without exposing sensitive data.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Exception boundaries and custom error messages | Handle expected failures without hiding bugs. |
| 2 | Configuration, environment variables, and secret hygiene | Load settings from explicit sources safely. |
| 3 | Timeouts, retries, backoff, and logging | Make network-like work bounded and observable. |
| 4 | Recovery plans, cache fallback, tests, and capstone | Build a robust API data fetcher with clear failure behavior. |

## 📚 Lessons

1. `01-exception-boundaries-and-failure-policy.md`
2. `02-custom-exceptions-and-error-messages.md`
3. `03-configuration-environment-and-secrets-safety.md`
4. `04-retries-timeouts-and-backoff.md`
5. `05-resource-management-recovery-and-fallbacks.md`
6. `06-robust-api-data-fetcher-capstone.md`

## 🧪 Capstone

Build a **robust API data fetcher** that can:

- Load non-secret defaults from a TOML file.
- Read secrets from environment variables without printing them.
- Validate that target URLs are HTTPS and belong to an allowlisted host.
- Fetch JSON with a timeout.
- Retry only transient failures with a small backoff policy.
- Cache the last good response to a local JSON file.
- Fall back to cached data only when the program can label it clearly.
- Log safe operational events without raw tokens, private URLs, or full payloads.
- Include tests for configuration loading, URL validation, retry policy, JSON parsing, cache fallback, and error messages.

## 🧼 Quality Gates

- The learner can explain which errors should be handled locally and which should be allowed to fail fast.
- The learner can write narrow `except` clauses instead of catching every exception.
- The learner can design small custom exceptions for application boundaries.
- The learner can separate non-secret configuration from secret environment variables.
- The learner can use timeouts and bounded retries instead of waiting forever.
- The learner can avoid retrying unsafe operations blindly.
- The learner can preserve a last-good cache without confusing stale data for fresh data.
- The learner can test failure paths without real network calls.

## 🧭 Prerequisites And Review Links

Month 07 depends on earlier Core Python habits. Learners who feel shaky should review these before starting the capstone:

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Functions and modularity | Reliability code becomes hard to test when every step is mixed into one long script. | Month 01 function boundaries and Month 02 entry points. |
| Files, paths, and JSON | Configuration files and caches are external input, not trusted Python objects. | Month 03 JSON/storage lessons and Month 06 context-manager lessons. |
| Dataclasses and dictionaries | Retry policies, settings, and fallback reports should have clear shapes. | Month 03 structured-record lessons. |
| Testing basics | Failure paths need tests before a learner can trust their recovery code. | Month 05 behavior tests and debugging workflow. |
| Iterators and resource ownership | Network and file workflows must close resources and avoid loading unlimited data. | Month 06 resource-safety lessons. |

> Reliability is not the same as "never crashing." A reliable program fails loudly when it must, recovers only when it can prove recovery is safe, and leaves enough evidence for a developer to understand what happened.

## 🎓 Professional Study Expectations

This month should feel like a small production-readiness module. The learner is no longer only asking "does the happy path work?" They are learning to predict failure, label it, contain it, and test it.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Failure policy | Learner can sort expected input failures, environmental failures, transient service failures, and programmer bugs into different handling strategies. |
| Exception design | Learner uses custom exceptions at application boundaries without replacing useful built-in exception detail. |
| Secret handling | Learner keeps tokens out of files, logs, terminal output, tracebacks shown to users, and committed examples. |
| Retry discipline | Learner uses timeouts, retry budgets, delay caps, and transient-error classification instead of retrying everything. |
| Recovery honesty | Learner labels cache fallback clearly and refuses stale or corrupt cached data. |
| Test strategy | Learner proves failure behavior with fakes, temporary folders, injectable sleep functions, and local fixtures instead of live network calls. |
| Observability | Learner records safe counts, causes, operation names, and statuses without exposing private payloads or credentials. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A short failure-policy note explaining which failures the fetcher handles, retries, reports, or allows to stop the program.
- A `settings.toml` example that contains only non-secret defaults.
- Environment-variable setup notes that explain where secrets come from without showing real tokens.
- A retry-policy object or equivalent configuration with a documented attempt count, delay cap, and retryable status list.
- A cache format that stores payload metadata, creation time, and freshness rules.
- Tests for invalid configuration, missing secrets, blocked URLs, transient fetch failures, permanent failures, stale cache, corrupt cache, and safe error messages.
- A README section explaining limitations, including no guaranteed safe concurrent writes to the same cache file unless the learner adds a lock or single-writer design.

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 07 capstone or a learner's final project reflection.

| Level | Description |
|---|---|
| Needs work | Happy path works, but failures are broad, messages leak detail, tests depend on live services, or cache fallback is unclear. |
| Meets expectations | Configuration, URL validation, retries, cache fallback, and tests are separated into understandable modules with safe messages. |
| Strong | The project has explicit failure categories, deterministic failure tests, safe logging, bounded retry behavior, and documented recovery tradeoffs. |
| Professional | The learner can defend each policy choice, explain known limits, and show evidence that secrets, private paths, raw payloads, and stale cache states are handled intentionally. |

## 🔗 Core References

- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Python 3.14 Built-in Exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Python 3.14 `os.environ` documentation](https://docs.python.org/3.14/library/os.html#os.environ)
- [Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)

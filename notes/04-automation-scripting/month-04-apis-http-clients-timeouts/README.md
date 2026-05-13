# Month 04: APIs, HTTP Clients, and Timeouts

## 🎯 Month Goal

Build small Python automation tools that collect data from HTTP APIs without hanging forever, leaking secrets, or trusting every response blindly.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | API mental models, URLs, requests, and responses | Explain how scripts talk to web services. |
| 2 | Safe HTTP clients with `urllib.request` | Build a small client with headers, timeouts, and error handling. |
| 3 | Timeouts, retries, pacing, and JSON validation | Make network automation reliable without being aggressive. |
| 4 | API sync capstone | Produce a local JSON report from mocked API pages. |

## Lessons

1. `01-api-mental-models-urls-requests-responses.md`
2. `02-building-a-safe-http-client-with-urllib.md`
3. `03-timeouts-retries-and-rate-friendly-pacing.md`
4. `04-json-payloads-validation-and-error-handling.md`
5. `05-tokens-secrets-and-private-response-data.md`
6. `06-api-data-sync-capstone.md`

## Capstone

Create an API data sync tool that accepts a configured base URL, fetches paginated JSON through an injected transport, validates each item, summarizes safe public fields, and writes a local sync report. The capstone uses a fake HTTP transport so learners can test behavior without depending on the public internet.

## Quality Gates

- Learner can describe URL parts, request methods, headers, response status codes, and JSON bodies.
- Learner can set explicit timeouts and handle `URLError`, `HTTPError`, `TimeoutError`, and malformed JSON.
- Learner can protect tokens and redact private-looking response fields.
- Learner can test API automation with fakes instead of live services.
- Learner can keep sync tools lightweight, respectful, and safe to rerun.


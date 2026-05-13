# Month 05: Financial APIs And Data Validation

## 🎯 Month Goal

By the end of this month, you will be able to design a small market-data fetcher that treats remote API data as untrusted, protects API keys, validates JSON payloads, handles rate limits honestly, caches bounded responses, and produces educational reports without investment advice.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | API mental models and provenance | Explain where market data comes from and why source, timestamp, and limitations matter. |
| 2 | Request boundaries and secrets | Build request objects with timeouts, headers, rate-limit awareness, and API-key safety. |
| 3 | JSON validation and typed records | Convert provider payloads into validated `Decimal` and date-based Python objects. |
| 4 | Fetcher capstone | Ship a local, fictional-data market data fetcher with mocks, cache fallback, and deterministic tests. |

## Lessons

1. `01-api-mental-models-data-provenance-and-limits.md`
2. `02-request-boundaries-api-keys-and-rate-limits.md`
3. `03-validating-json-market-data.md`
4. `04-caching-staleness-and-retry-decisions.md`
5. `05-tests-mocks-and-provider-contracts.md`
6. `06-market-data-fetcher-capstone.md`

## Capstone

Build a market-data fetcher that reads a fictional provider response, validates symbols, dates, prices, timestamps, and source metadata, handles temporary provider failures without hiding invalid data, writes a bounded cache, and produces a privacy-aware JSON report that states provenance and limitations.

## Quality Gates

- Learner can explain why API data must be validated before financial use.
- Learner can protect API keys and avoid logging secrets.
- Learner can parse money-like prices with `Decimal`, not `float`.
- Learner can test provider behavior with mocks and fixtures instead of live services.
- Learner can describe market-data output as educational observations, not trading advice.

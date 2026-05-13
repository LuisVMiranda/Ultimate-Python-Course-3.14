# Month 11: Web Security Review and Hardening

## 🎯 Month Goal

Teach learners how to review a Python web application like a careful backend developer: find risky boundaries, harden common web failure points, write regression tests for security behavior, and document what is safe versus what still needs professional infrastructure.

By the end of this month, learners should be able to perform a practical security review of a small web app, improve output encoding, data access, authentication boundaries, session handling, authorization checks, and release evidence without pretending that a checklist replaces expert review.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Security review mindset and threat modeling | Map assets, actors, trust boundaries, and likely failures. |
| 2 | Output, headers, and data access hardening | Reduce XSS, injection, unsafe redirects, and query risks. |
| 3 | Authentication, sessions, and authorization review | Check identity, ownership, cookie, and failure-message behavior. |
| 4 | Regression tests and capstone checklist | Prove hardening behavior and produce review evidence. |

## Lessons

1. `01-security-review-mindset-and-threat-modeling.md`
2. `02-xss-output-encoding-and-security-headers.md`
3. `03-sql-data-access-and-input-boundaries.md`
4. `04-auth-session-and-authorization-hardening.md`
5. `05-security-regression-tests-and-review-evidence.md`
6. `06-security-checklist-implementation-capstone.md`

## Capstone

Harden a small private notes or task dashboard. The learner will create a threat model, fix unsafe output and redirects, replace risky SQL construction with allowlisted query helpers, review session and ownership checks, add regression tests for common attacks, and write a release-ready security checklist.

The capstone remains standard-library-first so learners understand the underlying ideas. Professional systems usually use framework middleware, hardened session stores, managed databases, observability tools, dependency scanners, web application firewalls, and formal security review.

## Quality Gates

- Learner can identify assets, actors, trust boundaries, and realistic misuse cases.
- Learner can explain why escaping depends on output context.
- Learner can use parameterized SQL plus allowlists for identifiers and sort options.
- Learner can separate authentication from authorization.
- Learner can test security behavior without live attackers or real secrets.
- Learner can document residual risk honestly instead of declaring an app "secure."

# Month 06: Authentication, Authorization, and Secure Cookies

## 🎯 Month Goal

Build a small private dashboard that can register a learner, verify login attempts, create signed session cookies, protect private routes, enforce ownership checks, and defend state-changing forms with CSRF tokens.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Authentication mental models and password storage | Explain identity, credentials, sessions, salts, and password hashes. |
| 2 | Session cookies and login/logout workflows | Create tamper-evident cookies and server-side sessions. |
| 3 | Authorization and CSRF protection | Protect routes by role, ownership, and form token checks. |
| 4 | Testing and capstone integration | Build and test a private dashboard with clear security boundaries. |

## Lessons

1. `01-authentication-mental-models.md`
2. `02-password-storage-and-login-flow.md`
3. `03-signed-session-cookies-and-lifecycle.md`
4. `04-authorization-roles-and-ownership-checks.md`
5. `05-csrf-protection-and-secure-form-workflows.md`
6. `06-private-dashboard-capstone.md`

## Capstone

Create a standard-library-first private dashboard for personal notes. The project supports registration, login, logout, signed session cookies, route guards, note ownership, CSRF-protected form submissions, and focused tests. The capstone is intentionally local and educational; production systems should use mature frameworks, HTTPS, hardened cookie/session settings, rate limits, auditing, and well-reviewed authentication libraries.

## Quality Gates

- Learner can distinguish authentication from authorization.
- Learner can explain why passwords are salted and hashed rather than stored directly.
- Learner can create and verify tamper-evident signed cookie values.
- Learner can protect private routes with session checks and ownership checks.
- Learner can explain how CSRF tokens reduce unwanted cross-site form submissions.
- Learner can test login, logout, unauthorized access, forbidden ownership, and invalid CSRF flows.

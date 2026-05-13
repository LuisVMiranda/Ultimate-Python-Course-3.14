# Month 08: Web Security Foundations

## 🎯 Month Goal

By the end of this month, learners can review small Python web application patterns for common defensive weaknesses, explain why XSS, SQL injection, CSRF, session mistakes, and access-control bugs happen, and build a **vulnerable-pattern review** tool that turns code-review observations into a neutral remediation report.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Web security mindset and browser boundaries | Explain how requests, responses, cookies, templates, and databases create trust boundaries. |
| 2 | XSS and SQL/data-access defenses | Identify unsafe output rendering and unsafe query construction in small examples. |
| 3 | CSRF, sessions, authentication, and authorization | Review state-changing requests, cookies, roles, ownership, and least privilege. |
| 4 | Evidence, tests, review language, and capstone | Generate a local vulnerable-pattern review report with deterministic tests. |

## 📚 Lessons

1. `01-web-security-mental-models-and-defensive-scope.md`
2. `02-cross-site-scripting-and-output-encoding.md`
3. `03-sql-injection-and-safe-data-access.md`
4. `04-csrf-session-cookies-and-state-changing-requests.md`
5. `05-authentication-authorization-and-access-control-reviews.md`
6. `06-vulnerable-pattern-review-capstone.md`

## 🧪 Capstone

Build a **vulnerable-pattern review** command-line tool that can:

- Read approved local JSON review notes for a fictional Python web application.
- Classify defensive review items for XSS, SQL injection, CSRF, session handling, authentication, and authorization.
- Require evidence, location, impact, confidence, and a safe remediation hint for every finding.
- Redact sensitive tokens, cookies, passwords, and authorization headers before writing reports.
- Produce JSON and Markdown output for team review.
- Include `unittest` coverage for validation, redaction, classification, sorting, and report output.

## 🧼 Quality Gates

- Learner can distinguish defensive review from unauthorized testing, scanning, exploitation, or bypass attempts.
- Learner explains browser, template, database, cookie, session, and role boundaries in beginner-friendly language.
- Learner prefers output encoding, parameterized queries, anti-CSRF tokens, secure cookie attributes, and server-side authorization checks.
- Learner uses neutral review language: possible pattern, evidence needed, recommended control, owner review.
- Learner tests review logic with deterministic local fixtures.

## 🔗 Core References

- [Python 3.14 `html`](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `sqlite3`](https://docs.python.org/3.14/library/sqlite3.html)
- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `http.cookies`](https://docs.python.org/3.14/library/http.cookies.html)
- [Python 3.14 `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [OWASP Cross Site Scripting Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [OWASP SQL Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

# Month 11: Security Testing and Safe Labs

## 🎯 Month Goal

By the end of this month, learners can design defensive security labs, write focused tests for security-sensitive behavior, use harmless local fixtures, document authorization boundaries, and build a **defensive test suite** that proves common controls keep working without scanning live systems or teaching offensive shortcuts.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Safe lab scope and authorization | Define what may be tested, who approved it, and what must stay out of scope. |
| 2 | Security test cases and fixtures | Turn risks into deterministic `unittest` checks using local examples only. |
| 3 | Access control, validation, and regression tests | Prove deny-by-default behavior, safe parsing, and redaction expectations. |
| 4 | Reports, evidence, and capstone | Build a defensive test suite that produces safe JSON and Markdown reports. |

## 📚 Lessons

1. `01-safe-lab-scope-authorization-and-boundaries.md`
2. `02-turning-risks-into-security-test-cases.md`
3. `03-harmless-fixtures-and-deterministic-test-data.md`
4. `04-access-control-validation-and-regression-tests.md`
5. `05-security-test-reports-and-failure-triage.md`
6. `06-defensive-test-suite-capstone.md`

## 🧪 Capstone

Build a **defensive test suite** command-line tool that can:

- Read a local lab plan fixture.
- Validate authorization, target type, allowed categories, and output boundaries.
- Run harmless local checks for input validation, redaction, and access-control behavior.
- Keep test data fictional and deterministic.
- Produce JSON and Markdown reports with neutral review language.
- Avoid live scanning, exploit execution, credential guessing, denial-of-service behavior, and real user data.
- Include `unittest` coverage for plan validation, fixture safety, deny-by-default authorization, redaction, report output, and failure summaries.

## 🧼 Quality Gates

- Learner can explain the difference between defensive security testing and unauthorized probing.
- Learner writes tests against local functions and fixtures instead of live services.
- Learner uses deterministic fixtures so failures are reproducible.
- Learner treats security tests as regression protection for validation, authorization, and redaction.
- Learner produces reports that help remediation without exposing secrets or personal data.

## 🔗 Core References

- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `unittest.mock`](https://docs.python.org/3.14/library/unittest.mock.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [NIST SP 800-115: Technical Guide to Information Security Testing and Assessment](https://csrc.nist.gov/pubs/sp/800/115/final)


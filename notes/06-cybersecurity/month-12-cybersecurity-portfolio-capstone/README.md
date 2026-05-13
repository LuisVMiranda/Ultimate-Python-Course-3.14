# Month 12: Cybersecurity Portfolio Capstone

## 🎯 Month Goal

By the end of this month, learners can design, build, test, and present a **defensive automation project** that proves practical cybersecurity skill without crossing authorization, privacy, or misuse boundaries.

The capstone is a local evidence-review tool: it reads an approved project plan, inspects fictional files inside a bounded workspace, produces redacted JSON and Markdown reports, and includes tests that prove the guardrails work.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Scope, ethics, and portfolio requirements | Define a defensive project that is safe, useful, and reviewable. |
| 2 | Project layout, configuration, and data model | Create a maintainable package-style structure and validated plan model. |
| 3 | Local evidence collection and redaction | Collect hashes and observations from fictional files inside approved boundaries. |
| 4 | Reporting, tests, and presentation | Produce safe reports, acceptance tests, and portfolio documentation. |

## 📚 Lessons

1. `01-capstone-scope-ethics-and-portfolio-requirements.md`
2. `02-project-structure-configuration-and-data-models.md`
3. `03-bounded-evidence-collection-and-redaction.md`
4. `04-report-generation-cli-and-review-artifacts.md`
5. `05-quality-gates-tests-packaging-and-portfolio-readme.md`
6. `06-defensive-automation-project-capstone.md`

## 🧪 Capstone

Build a **defensive automation project** command-line tool that can:

- Read a local capstone plan fixture.
- Validate authorization, allowed categories, source roots, report roots, and privacy boundaries.
- Inspect fictional local files only.
- Compute SHA-256 hashes for evidence records.
- Detect simple defensive review signals such as secret-like text, personal-data-like text, and oversized files.
- Redact sensitive evidence before writing reports.
- Produce JSON and Markdown review artifacts.
- Include `unittest` coverage for scope validation, path boundaries, redaction, collection limits, report output, and CLI behavior.
- Present the project in a portfolio README without publishing secrets, real incident data, or offensive instructions.

## 🧼 Quality Gates

- Learner can explain what the tool does and what it refuses to do.
- Learner can keep all collection inside approved local folders.
- Learner can separate planning, collection, analysis, reporting, CLI parsing, and tests.
- Learner can run deterministic tests using harmless fixtures.
- Learner can write a portfolio README that describes defensive value, limitations, and verification evidence.

## 🔗 Core References

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)
- [OWASP Secure Coding Practices Quick Reference Guide](https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)


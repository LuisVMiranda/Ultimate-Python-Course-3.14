# Month 01: Secure Coding Fundamentals

## 🎯 Month Goal

By the end of this month, learners can look at ordinary Python input, files, logs, and reports through a defensive lens. They will build a small **input risk checklist** that classifies untrusted data, validates it with allowlists, protects file boundaries, redacts sensitive evidence, and produces a reviewable security summary.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Security mindset, ethics, and trust boundaries | Explain what defensive Python work is allowed to do. |
| 2 | User input, validation, and normalization | Classify risky input before using it. |
| 3 | Files, paths, output, errors, and logs | Avoid path traversal, information leaks, and noisy failures. |
| 4 | Checklist design, tests, and capstone review | Build and test a beginner-friendly input risk checklist. |

## 📚 Lessons

1. `01-security-mindset-and-ethical-boundaries.md`
2. `02-trusting-inputs-and-data-boundaries.md`
3. `03-allowlist-validation-and-normalization.md`
4. `04-safe-paths-files-and-output-handling.md`
5. `05-defensive-error-handling-logging-and-redaction.md`
6. `06-input-risk-checklist-capstone.md`

## 🧪 Capstone

Build an **input risk checklist** command-line tool that can:

- Accept a small list of proposed inputs.
- Label each input by source, sensitivity, and intended use.
- Flag risky patterns without executing or probing anything.
- Recommend validation, redaction, storage, and testing actions.
- Write a JSON review report for a teammate.
- Include `unittest` coverage for the risk rules.

## 🧼 Quality Gates

- Learner can explain the difference between defensive review and unauthorized testing.
- Learner treats command-line arguments, form fields, filenames, logs, and config values as untrusted until checked.
- Learner uses allowlists, length limits, type conversion, and semantic rules before risky use.
- Learner avoids path traversal, unsafe shell construction, secret leaks, and full-solution answer keys.
- Learner can write tests that prove unsafe inputs are rejected or flagged.

## 🔗 Core References

- [Python 3.14 Tutorial](https://docs.python.org/3.14/tutorial/index.html)
- [Python 3.14 Standard Library](https://docs.python.org/3.14/library/index.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

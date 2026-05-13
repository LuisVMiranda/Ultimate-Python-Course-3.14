# Month 12: Professional Capstone, Review, Refactor, and Release

## 🎯 Month Goal

By the end of this month, learners should be able to turn a useful Python idea into a small professional package: planned, structured, tested, documented, reviewed, packaged, and presented as portfolio evidence. The month builds toward a **complete tested Python package** named `taskaudit` that checks task records, reports risky items, and ships with a clean command-line interface.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Capstone requirements and project planning | Define a realistic project contract and success criteria. |
| 2 | Architecture, boundaries, and refactoring | Split the package into testable modules with clear responsibilities. |
| 3 | Tests, quality checks, and documentation | Protect behavior with tests and explain the tool for users. |
| 4 | Release readiness and portfolio polish | Prepare a local release artifact and a professional project story. |

## 📚 Lessons

1. `01-capstone-planning-and-requirements.md`
2. `02-project-architecture-and-boundaries.md`
3. `03-refactoring-with-tests-and-quality-gates.md`
4. `04-documentation-cli-and-user-experience.md`
5. `05-release-checklists-versioning-and-security.md`
6. `06-complete-tested-python-package-capstone.md`

## 🧪 Capstone

Build a **complete tested Python package** named `taskaudit` that can:

- Read a CSV file of work tasks.
- Validate required fields and safe statuses.
- Detect overdue or high-priority tasks.
- Produce a short Markdown report.
- Offer a small command-line interface.
- Include behavior tests and edge-case tests.
- Use a `pyproject.toml` package layout.
- Document install, usage, tests, limitations, and future improvements.
- Prepare a local release artifact without publishing secrets or private data.

## 🧼 Quality Gates

- The learner can describe the project audience, inputs, outputs, and non-goals.
- The learner can separate CLI parsing from business logic.
- The learner can refactor code while preserving tests.
- The learner can explain what each test protects.
- The learner can write a README that a stranger can follow.
- The learner can avoid leaking private task data in examples, logs, or reports.
- The learner can use version numbers and release notes honestly.
- The learner can produce a portfolio summary that explains tradeoffs, not just features.
- The learner can identify what should not be automated or optimized yet.

## 🧭 Prerequisites And Review Links

Month 12 assumes the learner is ready to combine the full Core Python path into one professional handoff. Anyone who still feels shaky should revisit the earlier months before attempting the capstone release flow.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Functions and modularity | Capstones become unreviewable when parsing, analysis, reporting, and CLI work all live in one file. | Month 01 function boundaries and Month 02 project structure. |
| Data modeling and validation | Package behavior depends on stable record shapes, predictable errors, and explicit field rules. | Month 03 structured records and validation boundaries. |
| Testing and debugging | Refactoring and release review need evidence that behavior still works after change. | Month 05 test design, debugging workflow, and quality gates. |
| Resource ownership | File input/output, temporary artifacts, and generated reports need predictable cleanup and boundaries. | Month 06 context managers and resource-safety lessons. |
| Reliability thinking | A professional package must handle invalid files, missing fields, and user mistakes honestly. | Month 07 failure policy, safe messages, and recovery judgment. |
| Packaging and release basics | Final delivery depends on project metadata, entry points, and documentation discipline. | Month 08 package layout, `pyproject.toml`, and release checks. |
| Performance and scope judgment | Final polish should target clarity and measured risk, not random optimization. | Month 11 profiling and algorithmic-tradeoff lessons. |

> The final Core Python capstone is not a "use every feature" challenge. It is a proof-of-judgment challenge: can you build something small, useful, testable, reviewable, and honest about its limits?

## 🗺️ Lesson-To-Capstone Map

Each lesson should visibly strengthen one part of the final `taskaudit` package.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-capstone-planning-and-requirements.md` | Project contract | Defines audience, scope, non-goals, safety rules, and success criteria |
| `02-project-architecture-and-boundaries.md` | Package layout | Separates CLI, parsing, analysis, reporting, and models into reviewable modules |
| `03-refactoring-with-tests-and-quality-gates.md` | Refactor plan + safety net | Protects behavior while the package becomes cleaner and easier to maintain |
| `04-documentation-cli-and-user-experience.md` | README and command surface | Makes the tool understandable and runnable by another person |
| `05-release-checklists-versioning-and-security.md` | Release checklist | Prevents privacy leaks, misleading claims, and incomplete handoffs |
| `06-complete-tested-python-package-capstone.md` | Final package | Combines planning, code quality, docs, tests, release evidence, and portfolio framing |

## 🎓 Professional Study Expectations

Month 12 should feel like a mini final project review, not like another syntax month. The learner is expected to make tradeoffs, defend scope, and explain why the package is ready for a careful local handoff.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Scope discipline | Learner keeps the package small enough to finish and resists adding unrelated features such as live integrations or GUI extras. |
| Architecture | Learner can explain why parsing, validation, analysis, reporting, and CLI logic live in separate places. |
| Refactoring discipline | Learner changes structure while preserving tested behavior and can explain what stayed the same. |
| Release honesty | Learner documents known limits, local-only assumptions, and unsupported workflows instead of pretending the package is production-ready. |
| Security and privacy | Learner keeps fake task data sanitized, avoids leaking private text in reports or failures, and treats paths/files as untrusted input. |
| Documentation quality | A reviewer can install, run, test, and understand the package from the README without extra oral explanation. |
| Portfolio communication | Learner can present the project as evidence of judgment, not only evidence of typing. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A concise project contract showing user, input, output, non-goals, privacy rules, and release criteria.
- A package layout under `src/` with clear module ownership and a small CLI boundary.
- A `pyproject.toml` file with accurate project metadata and Python version requirements.
- A fake CSV fixture and deterministic tests proving risk detection, report generation, and CLI behavior.
- A README that explains install, usage, test execution, sample output, limitations, and future improvements.
- A short release note or handoff note that explains what changed in the current version and what remains intentionally out of scope.
- A portfolio-ready summary that explains audience, design decisions, quality checks, and honest tradeoffs.

## 🧠 Common Failure Patterns To Watch

The strongest Month 12 projects usually fail in ordinary ways, not exotic ones. Learners should actively review for these issues before calling the project finished.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| One-file package design | Hard to test and hard to review | Split by responsibility and keep file I/O at the edges |
| Tests that only cover the happy path | Refactors become risky | Add invalid CSV rows, missing fields, and edge-case checks |
| README that assumes the reader knows the project already | Reviewers cannot reproduce behavior | Document install, input shape, output shape, and examples clearly |
| Sample data that looks too real | Privacy trust drops | Use obviously fictional, sanitized task records |
| Version number with no explanation | Handoff feels careless | Pair the version with a short release note |
| Feature creep late in the month | Core quality gets weaker | Protect the non-goals and finish the promised scope well |
| Claiming production readiness without evidence | Portfolio trust drops | State "local learning release" unless stronger deployment proof exists |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 12 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The package runs once but structure, docs, tests, or safety boundaries are incomplete or unclear. |
| Meets expectations | The package has a clear project contract, separated modules, useful tests, a readable README, and a safe local release story. |
| Strong | The learner shows thoughtful refactoring, deterministic tests, privacy-safe examples, and clear explanation of tradeoffs and non-goals. |
| Professional | The learner can defend architecture, test strategy, release boundaries, and known limitations with evidence instead of vague claims. |

## 👩‍🏫 Instructor Notes

- Encourage learners to keep the capstone local-only. Do not pressure them into public publishing or live service integration just to look more advanced.
- Review the README as seriously as the code. A professional package fails the handoff if another person cannot run it safely.
- Ask learners what they deliberately did **not** build. Scope control is one of the core outcomes of the month.
- Prefer one well-finished package over a larger but unstable tool with weak tests and vague documentation.

## 🔗 Core References

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

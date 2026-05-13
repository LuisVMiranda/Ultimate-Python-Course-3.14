# Core Python Quality Audit - 2026-05-01

## Scope

Audited all Markdown notes under `notes/00-core-python/` using:

- `AI/skills/tutorial-writing.md`
- `AI/skills/python-code-review.md`
- `AI/COURSE_STANDARDS.md`
- `AI/PROOFREADING_STANDARDS.md`

The pass checked tutorial structure, learning depth, tables, quote blocks, code fences, practice tasks, knowledge checks, answer-key style, official resource ordering, code readability, Python 3.14 syntax compatibility, and topic consistency across Core Python.

## Current Metrics

| Metric | Result |
|---|---:|
| Lesson files checked | 48 |
| Contract-critical failures after remediation | 0 |
| Lessons missing `Common Mistakes` before remediation | 3 |
| Lessons missing `Common Mistakes` after remediation | 0 |
| Lessons under 10 KB after Month 03/04 remediation | 32 |
| Lessons at least 10 KB after Month 03/04 remediation | 16 |
| Month 03/04 lesson files at least 10 KB | 12 |
| Python code-fence syntax failures after remediation | 0 |

## High-Level Finding

Core Python is structurally coherent and contract-compliant, but not yet uniformly university-depth. The strongest files are the later capstones and Month 07/08 reliability-oriented lessons. The weakest pattern is not missing sections anymore; it is depth variance. Many lessons are valid tutorials, but several read like strong bootcamp lessons rather than degree-level course chapters.

## Remediation Completed

### Month 01 Foundation Depth

Added degree-level extension sections to all Month 01 lessons:

- `01-mental-models-and-setup.md`: environment layers, executable/current-directory diagnostics, reproducible setup notes.
- `02-values-variables-and-types.md`: data meaning, units, precision, `Decimal`, and boundary conversion reasoning.
- `03-control-flow-and-user-input.md`: state modeling, validation boundaries, and design-review questions.
- `04-functions-and-modularity.md`: function contracts, side effects, invalid input, and contract-first thinking.
- `05-collections-files-and-errors.md`: data shape, trust boundaries, and beginner schema validation.
- `06-testing-debugging-and-capstone.md`: beginner test strategy, failure investigation records, and capstone review criteria.

### Month 02 Contract Consistency

Added explicit `Common Mistakes` sections to:

- `03-standard-library-file-tools.md`
- `04-command-line-interfaces-with-argparse.md`
- `05-testing-project-logic.md`

These sections now cover dry-run safety, race-condition limits, path privacy, `argparse` import-time mistakes, CLI exit behavior, shell-injection risk, brittle filesystem tests, and coverage-quality confusion.

### Month 03 Academic Reinforcement

Expanded all Month 03 lessons and the month README:

- Added university-level study expectations and portfolio evidence to `README.md`.
- Added degree-level extensions for data lifecycles, invariants, value objects, runtime validation boundaries, schema migration, reconciliation, audit trails, and capstone evaluation.
- Added advanced practice labs and seminar discussion prompts that require learners to defend modeling, validation, persistence, privacy, and money-handling decisions.
- Raised all six Month 03 lesson files to at least 10 KB.

### Month 04 Design Reinforcement

Expanded all Month 04 lessons and the month README:

- Added university-level study expectations and portfolio evidence to `README.md`.
- Added degree-level extensions for object identity, aliasing, command-query separation, invariant proof, behavioral contracts, substitutability, ports/adapters, dependency direction, contract tests, and plugin threat modeling.
- Added advanced practice labs and seminar discussion prompts that require learners to justify class choices, protocol design, test strategy, dependency boundaries, and plugin safety.
- Raised all six Month 04 lesson files to at least 10 KB.

## Remaining Quality Gaps

### 1. Depth Variance

Most non-capstone lessons remain under 10 KB. File size is not a perfect proxy for quality, but the pattern shows that many lessons need more advanced learning opportunities:

- deeper case studies
- design-review prompts
- debugging investigations
- job-style constraints
- explicit assessment rubrics
- security and reliability tradeoffs
- small extension exercises that bridge to later months

### 2. Early Month 02 Still Looks Thin

The thinnest lesson after this pass is:

- `notes/00-core-python/month-02-modules-projects-and-files/02-modules-imports-and-entry-points.md`

It likely needs a deeper treatment of import resolution, `__name__`, module side effects, package boundaries, and entry-point testing.

### 3. Month 03 and Month 04 Academic Reinforcement Completed

The earlier Month 03 and Month 04 depth gap is now remediated at the first pass level. Future reviews can still tune examples or add executed snippet tests, but the main gap around invariants, schema evolution, validation boundaries, object identity, protocol design, dependency inversion, and rubric-based critique has been addressed.

### 4. READMEs Are Functional, Not Rich

Month README files are adequate planning pages, but they could become stronger study guides with:

- prerequisites
- instructor notes
- assessment rubric
- portfolio evidence
- estimated exercises
- links back to prior months

### 5. Code Examples Need Continued Runtime Verification

All Python fences parsed under Python 3.14.3, but parsing is not execution. Future passes should execute selected examples or extract runnable snippets into temporary files for behavior checks where practical.

## Recommended Next Remediation Slices

| Priority | Slice | Reason |
|---:|---|---|
| 1 | Month 02 depth upgrade | It is now structurally complete but still one of the thinnest professional-foundation months. |
| 2 | Month 01 and Month 02 size/depth pass | Early foundations still include the thinnest lesson files. |
| 3 | Month 07 reliability-depth pass | Several resilience lessons are structurally strong but still below 10 KB. |
| 4 | Month README enrichment beyond Months 03/04 | Improves course navigation and instructor-grade usability. |
| 5 | Example execution harness | Moves from syntax confidence to behavior confidence. |

## Verification Commands Used

```powershell
uv run --python 3.14 python -
```

The verification script checked all 48 lesson files for required sections, tables, quote blocks, code fences, knowledge-check question counts, pointer-only answer keys, and Python code-fence syntax via `ast.parse`.

## Bottom Line

Core Python is now contract-clean and stronger at the beginner foundation level. To reach university-degree quality across the whole realm, continue with month-by-month depth upgrades rather than broad mechanical padding. The next best slice is Month 02, especially module/import reasoning and professional project structure.

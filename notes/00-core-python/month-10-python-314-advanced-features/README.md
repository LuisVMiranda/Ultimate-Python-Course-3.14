# Month 10: Python 3.14 Advanced Features

## 🎯 Month Goal

By the end of this month, learners should be able to use important Python 3.14 language and standard-library features without treating "new" as automatically "better." The month builds toward a **safe report generator** that validates input, renders trusted templates, documents type metadata carefully, copies outputs through a staging workflow, and writes compressed report archives.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Python 3.14 feature evaluation and compatibility habits | Decide when a new feature belongs in production code. |
| 2 | Template strings and deferred annotations | Render reports safely and inspect annotations intentionally. |
| 3 | `pathlib` copy/move helpers and `compression.zstd` | Move report files through safe filesystem and archive workflows. |
| 4 | Capstone build, testing, proofreading, and release review | Build a tested safe report generator. |

## 📚 Lessons

1. `01-python-314-feature-readiness-and-compatibility.md`
2. `02-template-strings-and-safe-rendering.md`
3. `03-deferred-annotations-and-annotationlib.md`
4. `04-pathlib-copy-move-and-staging-workflows.md`
5. `05-compression-zstd-and-efficient-archives.md`
6. `06-safe-report-generator-capstone.md`

## 🧪 Capstone

Build a **safe report generator** named `safereport` that can:

- Read a small trusted CSV or JSONL export.
- Validate required fields before rendering.
- Produce a plain HTML report from trusted template strings.
- Escape dynamic values before inserting them into HTML.
- Keep template rendering separate from file reading and writing.
- Copy finished reports into an archive folder with explicit overwrite policy.
- Optionally write a `.zst` compressed archive when `compression.zstd` is available.
- Include tests for parsing, validation, rendering, file staging, and compression decisions.

## 🧼 Quality Gates

- The learner can explain the difference between adopting a feature and depending on it blindly.
- The learner can describe how t-strings differ from f-strings.
- The learner can render dynamic values safely instead of concatenating untrusted text into HTML.
- The learner can explain Python 3.14 deferred annotation behavior.
- The learner can use `annotationlib.get_annotations()` with a format chosen for the job.
- The learner can describe why annotation introspection should be limited to trusted code.
- The learner can use `Path.copy()`, `Path.copy_into()`, `Path.move()`, and `Path.move_into()` with explicit overwrite and symlink decisions.
- The learner can use `compression.zstd.open()` for text report archives when available.
- The learner can keep file, compression, and rendering behavior testable through small functions.
- The learner can document version requirements clearly.

## 🧭 Prerequisites And Review Links

Month 10 works best after the learner already understands modules, file handling, validation, typing basics, testing, and packaging discipline. The goal is not to collect shiny new syntax. The goal is to evaluate which Python 3.14 features solve a real problem, which ones need compatibility notes, and which ones should stay out of a beginner-facing production script until the team can support them well.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Module boundaries | The capstone gets messy quickly if parsing, rendering, path handling, and archiving all live in one file. | Month 02 modules, entry points, and project layout. |
| Validation and data modeling | The report generator still starts with untrusted records and needs explicit field checks. | Month 03 validation habits and structured record design. |
| File safety | Copying and moving reports is only safe when destination rules, overwrite policy, and staging boundaries are explicit. | Month 02 file boundaries and Month 07 reliability decisions. |
| Testing mindset | New features are easier to adopt responsibly when learners can prove behavior with focused tests. | Month 05 testing, debugging, and quality gates. |
| Packaging and release habits | Version-sensitive features need honest documentation in project metadata and README notes. | Month 08 packaging, environment setup, and release expectations. |

> New features are not trophies. They are tools with adoption costs, compatibility constraints, and teaching tradeoffs.

## 🗺️ Lesson-To-Capstone Map

Each lesson should make one part of the final `safereport` utility easier to justify, implement, and test.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-python-314-feature-readiness-and-compatibility.md` | Feature-evaluation checklist | Helps learners explain why the capstone depends on selected 3.14 features and how it documents version requirements |
| `02-template-strings-and-safe-rendering.md` | Trusted-template rendering workflow | Supplies the rendering model for safe HTML output with escaped dynamic values |
| `03-deferred-annotations-and-annotationlib.md` | Annotation introspection judgment | Enables metadata inspection without pretending annotations are always safe or free to evaluate |
| `04-pathlib-copy-move-and-staging-workflows.md` | Safe staging and publishing path workflow | Defines how reports move from working output to final folders without hidden overwrite behavior |
| `05-compression-zstd-and-efficient-archives.md` | Optional archive-writing strategy | Adds `.zst` output support while keeping compression optional, testable, and version-aware |
| `06-safe-report-generator-capstone.md` | Final report generator | Combines validation, rendering, annotation display, staging, publishing, compression, and tests |

## 🎓 Professional Study Expectations

Month 10 should teach learners to slow down before adopting a feature just because it is recent. Professional engineers need to understand what the feature does, what it costs to support, and whether the rest of the team can read and maintain it.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Feature judgment | Learner can explain why a Python 3.14 feature helps this project instead of saying only that it is newer. |
| Rendering safety | Learner keeps trusted template structure separate from escaped dynamic data and does not confuse t-strings with automatic sanitization. |
| Annotation awareness | Learner understands deferred annotations, chooses an `annotationlib` format intentionally, and avoids introspecting untrusted annotations carelessly. |
| Filesystem discipline | Learner uses staging, copy, and move helpers with explicit overwrite, symlink, and destination rules. |
| Compression judgment | Learner treats `.zst` output as a feature with compatibility and deployment consequences, not as mandatory decoration. |
| Testability | Learner proves parsing, rendering, path, and archive decisions through small functions and targeted tests. |
| Version communication | Learner documents Python 3.14 requirements clearly in project docs and packaging metadata. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A `safereport` utility that reads a local CSV or JSONL export and validates records before rendering.
- A rendering path that keeps trusted template structure separate from untrusted field values.
- A small annotation-display feature that uses `annotationlib` deliberately instead of poking at `__annotations__` casually.
- A staging workflow that copies or moves finished reports with explicit destination policy.
- Optional `.zst` archive support that is clearly documented as a Python 3.14-dependent capability.
- Tests that cover parsing, validation, rendering, archive decisions, and file-publishing behavior without using fragile real paths or private data.
- A short compatibility note explaining which features require Python 3.14 and what fallback behavior exists when a feature is not available.

## 🧠 Common Failure Patterns To Watch

Advanced-feature months become weak when learners confuse novelty with design quality. Review for these issues before calling the capstone complete.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Adopting a new feature without a reason | The code becomes harder to support without becoming safer or clearer | State the problem first, then justify the feature |
| Treating t-strings as automatic HTML protection | Dynamic values can still be inserted unsafely if escaping rules are sloppy | Keep template structure trusted and escape external values deliberately |
| Introspecting annotations from untrusted code | Annotation evaluation can execute code or raise unexpected errors | Use `annotationlib` carefully and keep introspection limited to trusted code |
| Using copy or move helpers without destination policy | Reports can overwrite files or land in the wrong folder silently | Make staging, publish, and archive rules visible and test them |
| Making compression mandatory everywhere | A helpful archive format becomes a deployment blocker | Keep `.zst` output optional and document compatibility clearly |
| Hiding version requirements | Teammates cannot tell why the script fails under older interpreters | Put Python 3.14 requirements in docs, tests, and packaging metadata |
| Teaching clever feature demos before readable design | Learners remember syntax but not engineering judgment | Keep functions small, behavior testable, and boundaries obvious |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 10 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The tool runs, but feature choices are weakly justified, rendering safety is unclear, or version requirements are hidden. |
| Meets expectations | The tool validates input, renders safely, stages files deliberately, and documents Python 3.14 dependencies honestly. |
| Strong | The learner can defend feature choice, annotation-introspection boundaries, archive policy, and file workflow design while keeping the code readable. |
| Professional | The learner shows calm engineering judgment about compatibility, safety, maintainability, and when *not* to adopt a new feature. |

## 👩‍🏫 Instructor Notes

- Push learners to explain the business value of each Python 3.14 feature before they implement it. "Because it is new" is not enough.
- Keep the capstone local-first and defensive. The project is a safe report generator for trusted templates and controlled exports, not a generic templating engine or a document-publishing platform.
- Review t-string explanations carefully. Learners should understand that template string literals expose structure for custom processing; they do not automatically sanitize output.
- Review annotation guidance carefully. `annotationlib` is useful for controlled introspection, but introspecting annotations can execute code and should stay within trusted boundaries.
- Encourage explicit compatibility notes in `README.md`, `pyproject.toml`, and test expectations so version-sensitive features do not become hidden surprises.

## 🔗 Core References

- [Python 3.14 What’s New](https://docs.python.org/3.14/whatsnew/3.14.html)
- [Python 3.14 `string.templatelib` documentation](https://docs.python.org/3.14/library/string.templatelib.html)
- [Python 3.14 `annotationlib` documentation](https://docs.python.org/3.14/library/annotationlib.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `compression.zstd` documentation](https://docs.python.org/3.14/library/compression.zstd.html)
- [Python 3.14 `html` documentation](https://docs.python.org/3.14/library/html.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

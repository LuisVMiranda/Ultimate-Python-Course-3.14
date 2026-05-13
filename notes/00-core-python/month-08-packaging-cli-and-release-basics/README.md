# Month 08: Packaging, Command-Line Tools, and Release Basics

## 🎯 Month Goal

By the end of this month, learners should be able to turn a useful Python script into a small installable project. They will understand package layout, `pyproject.toml`, command-line entry points, dependency hygiene, documentation, versioning, and pre-release checks. The month builds toward an **installable command-line utility** that can be installed in a virtual environment, run from the terminal, tested without hidden state, and documented clearly enough for another developer to use.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Project layout and package boundaries | Convert script-shaped code into importable package modules. |
| 2 | `pyproject.toml`, metadata, and build basics | Describe what packaging tools need to build and install a project. |
| 3 | CLI entry points, tests, and local installs | Expose a reliable terminal command without depending on the current folder. |
| 4 | Dependency hygiene, documentation, versioning, and release checks | Prepare a small utility for safe sharing and portfolio review. |

## 📚 Lessons

1. `01-from-scripts-to-packages.md`
2. `02-pyproject-toml-and-project-metadata.md`
3. `03-installable-cli-entry-points.md`
4. `04-dependencies-virtual-environments-and-supply-chain-hygiene.md`
5. `05-documentation-versioning-and-release-checks.md`
6. `06-installable-cli-utility-capstone.md`

## 🧪 Capstone

Build an **installable command-line utility** named `taskcheck` that can:

- Read a Markdown task file.
- Count open and completed task markers.
- Detect malformed task lines without rewriting the file.
- Print a concise summary for terminal users.
- Return meaningful exit codes for success, warnings, and invalid input.
- Keep parsing logic separate from terminal input/output.
- Include `unittest` coverage for parsing, summaries, CLI behavior, and failure paths.
- Define project metadata and a console command in `pyproject.toml`.
- Include a short `README.md` with install, run, test, and troubleshooting instructions.

## 🧼 Quality Gates

- The learner can explain the difference between a script, a module, an import package, and a distribution package.
- The learner can use a `src/` layout without relying on the current working directory.
- The learner can identify the purpose of `[build-system]`, `[project]`, and `[project.scripts]`.
- The learner can install a local project into a virtual environment for testing.
- The learner can keep CLI parsing, business logic, and output formatting separate.
- The learner can describe basic dependency risks: unnecessary packages, broad version ranges, typo-squatting, and leaked tokens.
- The learner can write documentation that explains commands, inputs, outputs, and exit codes.
- The learner can run a small release checklist before sharing a package.

## 🧭 Prerequisites And Review Links

Month 08 works best after the learner already understands functions, modules, file handling, tests, and failure boundaries. The goal is not to turn beginners into package-index publishers. The goal is to help them package a small local tool so another developer can install it, run it, test it, and review it without special oral explanation.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Function boundaries | Packaging gets messy when parsing, validation, formatting, and CLI behavior all live in one function. | Month 01 function design and separation of concerns. |
| Modules and project layout | A package only makes sense if learners already understand imports, entry points, and why code should not depend on the current folder. | Month 02 modules, imports, and virtual environments. |
| Data validation and file boundaries | Installable tools still need safe input handling and predictable file behavior. | Month 03 storage and validation habits. |
| Testing and debugging | A packaged CLI is harder to trust if installation changes behavior and nobody tests the command surface. | Month 05 tests, debugging, and quality gates. |
| Reliability thinking | Release readiness depends on honest exit codes, controlled errors, and stable command behavior. | Month 07 failure policy, retries, and boundary discipline. |

> Packaging is not decoration added after the "real code" is done. Packaging is part of the handoff. It decides whether another person can use, test, and review your tool safely.

## 🗺️ Lesson-To-Capstone Map

Each lesson should make one part of the final `taskcheck` utility easier to design and defend.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-from-scripts-to-packages.md` | Package mental model | Splits script-shaped code into importable modules with clearer ownership |
| `02-pyproject-toml-and-project-metadata.md` | Metadata checklist | Defines Python version, project identity, and console-command wiring |
| `03-installable-cli-entry-points.md` | Command boundary | Exposes a terminal command without mixing parser logic into business rules |
| `04-dependencies-virtual-environments-and-supply-chain-hygiene.md` | Dependency review habit | Keeps runtime requirements narrow and teaches safer installation decisions |
| `05-documentation-versioning-and-release-checks.md` | README plus release checklist | Makes the tool understandable, testable, and reviewable by another person |
| `06-installable-cli-utility-capstone.md` | Final packaged utility | Combines layout, metadata, CLI behavior, tests, docs, and local release checks |

## 🎓 Professional Study Expectations

Month 08 should feel like the point where a useful script becomes a small product with a reliable installation and review story. The learner is expected to think about the experience of a teammate, reviewer, or future self using the tool in a fresh virtual environment.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Package structure | Learner can explain why `src/`, tests, documentation, and metadata live in separate places. |
| Installation discipline | Learner can install the project in a clean virtual environment and explain what that proves. |
| CLI design | Learner keeps parsing, validation, output formatting, and exit-code decisions reviewable. |
| Dependency judgment | Learner can justify each dependency and reject unnecessary packages or vague version ranges. |
| Release trust | Learner can explain what was tested before sharing the tool and what remains out of scope. |
| Documentation quality | Another developer can install, run, test, and troubleshoot the tool from the README. |
| Security awareness | Learner avoids embedding credentials, publishing private data, or teaching copy-paste package-index habits. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A package under `src/` that exposes `taskcheck` through a console entry point.
- A `pyproject.toml` file with accurate metadata, Python version requirements, and a clear script definition.
- A virtual-environment workflow that proves the tool works outside the original project folder.
- Tests for parsing, summary generation, CLI behavior, invalid input, and exit codes.
- A README that explains install, run, test, sample input, sample output, and known limits.
- A short release checklist or handoff note showing what was verified before sharing the tool locally.
- A brief explanation of dependency choices and why live publishing or real credentials were intentionally excluded.

## 🧠 Common Failure Patterns To Watch

Packaging work often looks finished too early because the code runs on the author's machine. Learners should review for these issues before calling the month complete.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Running code only from the project root | Imports appear to work until someone installs the package elsewhere | Test through an installed command inside a clean virtual environment |
| Treating `pyproject.toml` like copy-paste magic | Metadata drifts away from the real project contract | Explain each important field and keep only what the tool needs |
| Mixing CLI parsing with business logic | Tests become noisy and reuse drops | Keep parser, validator, formatter, and core analysis separate |
| Adding dependencies for tiny problems | Maintenance and supply-chain risk grow | Prefer the standard library unless a package solves a real need |
| Broad or careless version requirements | Installs become less predictable | State Python and dependency constraints intentionally |
| README that skips failure cases | Reviewers cannot tell what exit codes or malformed input mean | Document inputs, outputs, non-goals, and troubleshooting notes |
| Treating local learning release as public publishing practice | Learners drift into credentials, package-index uploads, or trust claims they cannot verify | Keep packaging examples local-only and explicit about their learning scope |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 08 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The utility runs locally, but packaging, docs, or tests depend too much on the original folder or undocumented setup. |
| Meets expectations | The utility installs in a clean virtual environment, exposes a clear CLI, includes useful tests, and has understandable documentation. |
| Strong | The learner can justify metadata, dependencies, exit codes, and review checks while keeping the tool small and local-only. |
| Professional | The learner can defend the full handoff story: structure, install workflow, test evidence, documentation, release limits, and supply-chain caution. |

## 👩‍🏫 Instructor Notes

- Keep the scope local. Do not push learners toward live publishing, package-index credentials, or public release theater just to make the project seem more advanced.
- Review the virtual-environment proof seriously. A package that only runs from the author's working directory is not actually packaged well.
- Ask learners why each dependency exists. The best Month 08 projects often remove packages rather than add them.
- Treat README quality as part of correctness. A clean `pyproject.toml` does not rescue a tool that another person cannot install or understand safely.

## 🔗 Core References

- [Python 3.14 Tutorial: Modules](https://docs.python.org/3.14/tutorial/modules.html)
- [Python 3.14 `venv` documentation](https://docs.python.org/3.14/library/venv.html)
- [Python 3.14 `__main__` documentation](https://docs.python.org/3.14/library/__main__.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: Creating and packaging command-line tools](https://packaging.python.org/en/latest/guides/creating-command-line-tools/)

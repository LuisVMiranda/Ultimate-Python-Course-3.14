# Month 05: Testing, Debugging, Logging, and Quality Gates

## 🎯 Month Goal

By the end of this month, learners should be able to protect Python programs with focused tests, read failures calmly, add useful logs, measure test coverage, and define small quality gates before shipping a beginner project. The month builds toward a **tested log analyzer** that parses realistic log lines, summarizes severity counts, reports suspicious patterns, and proves its behavior with tests.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Testing mindset, testable design, and `unittest` structure | Write small tests around pure behavior and edge cases. |
| 2 | Debugging tracebacks, breakpoints, assertions, and failure isolation | Reproduce bugs and diagnose them without guessing. |
| 3 | Logging, coverage, regression tests, and quality gates | Add operational visibility and measure what tests exercise. |
| 4 | Review, reliability, security, and capstone | Build a tested log analyzer with safe file handling and a quality checklist. |

## 📚 Lessons

1. `01-testing-as-a-design-habit.md`
2. `02-unittest-assertions-and-test-structure.md`
3. `03-debugging-tracebacks-and-breakpoints.md`
4. `04-logging-for-real-programs.md`
5. `05-coverage-regression-tests-and-quality-gates.md`
6. `06-tested-log-analyzer-capstone.md`

## 🧪 Capstone

Build a **tested log analyzer** that can:

- Read a UTF-8 text log file from a controlled path.
- Parse structured log lines such as `2026-05-01T09:15:00Z ERROR payment timeout`.
- Reject malformed lines without crashing the whole program.
- Count messages by severity.
- Find repeated warnings and errors.
- Generate a plain-text summary report.
- Log its own progress without exposing private log contents.
- Include tests for parsing, summarizing, error handling, report formatting, and file boundaries.

## 🧼 Quality Gates

- The learner can explain why tests should protect behavior instead of implementation details.
- The learner can write focused `unittest` test cases with clear assertions.
- The learner can use Python 3.14 assertion helpers where they make failures easier to understand.
- The learner can read a traceback and isolate the smallest failing input.
- The learner can add structured, low-noise logging without leaking secrets.
- The learner can use coverage as a signal, not as a vanity number.
- The learner can keep log parsing, summarizing, reporting, and file I/O separate.
- The learner can document what the capstone tests, what it does not test yet, and why.

## 🧭 Prerequisites And Review Links

Month 05 works best after the learner already trusts small functions, data boundaries, and file basics. Anyone who still feels lost should review earlier Core Python habits before treating testing as an advanced add-on.

| Prior Skill | Why It Matters Here | Review Point |
|---|---|---|
| Functions and modularity | Tests become noisy when input, printing, parsing, and decisions all live in one function. | Month 01 function boundaries and Month 02 module structure. |
| Collections and string handling | Debugging often starts with inspecting shapes, values, and unexpected text input. | Month 01 collection lessons and Month 02 standard-library practice. |
| Files and paths | Log-analysis projects depend on safe file boundaries and predictable UTF-8 handling. | Month 02 file work and Month 03 storage lessons. |
| Data modeling and validation | Clear record shapes make parser and report tests easier to reason about. | Month 03 data-modeling lessons. |
| Error handling basics | Tests should prove both accepted behavior and honest failure behavior. | Month 01 exception basics and Month 03 validation boundaries. |

> Testing is not extra paperwork after the code is done. It is part of how professionals decide whether the code is understandable, trustworthy, and safe to change.

## 🗺️ Lesson-To-Capstone Map

Each lesson should strengthen one visible part of the tested log analyzer rather than feeling like a disconnected theory month.

| Lesson | Main Deliverable | Capstone Contribution |
|---|---|---|
| `01-testing-as-a-design-habit.md` | Testing mental model | Teaches why parsing and summarizing logic should be isolated and testable |
| `02-unittest-assertions-and-test-structure.md` | Reliable test suite shape | Builds clear case naming, setup habits, and assertion choices for the analyzer |
| `03-debugging-tracebacks-and-breakpoints.md` | Failure-reading workflow | Helps learners diagnose malformed lines, bad expectations, and edge-case bugs |
| `04-logging-for-real-programs.md` | Safe logging design | Adds operational visibility without leaking private log contents |
| `05-coverage-regression-tests-and-quality-gates.md` | Verification checklist | Teaches how to measure gaps, preserve bug fixes, and define release discipline |
| `06-tested-log-analyzer-capstone.md` | Final project | Combines parser design, reporting, logging, tests, and review evidence |

## 🎓 Professional Study Expectations

Month 05 should feel like a shift from "my script worked once" to "I can prove what this program is supposed to do." The learner is expected to make code easier to inspect, easier to rerun, and safer to change.

| Assessment Area | Evidence Of Mastery |
|---|---|
| Test design | Learner can explain what behavior matters, what edge cases matter, and why each test exists. |
| Debugging discipline | Learner reproduces failures from evidence instead of guessing or editing randomly. |
| Logging judgment | Learner logs progress, counts, and status changes without dumping full private input. |
| Failure honesty | Learner tests malformed lines, missing files, and rejected input instead of only the happy path. |
| Quality gates | Learner can state what must pass before a small project is considered ready to hand off. |
| Separation of concerns | Learner keeps parsing, summarizing, reporting, and file I/O in separate units that can be tested independently. |
| Python 3.14 awareness | Learner uses current `unittest` practices and understands that modern tooling should improve clarity, not add complexity. |

## 🧾 Portfolio Evidence

By the end of the month, a strong learner should have:

- A small `unittest` suite with descriptive test names for parser, summary, and report behavior.
- At least one regression test that proves a previously broken case now stays fixed.
- A sample UTF-8 log fixture that is obviously fictional and safe to share.
- A short quality checklist describing what must pass before the analyzer is considered ready.
- Logging output that records safe operational progress without copying raw sensitive log lines.
- A note explaining current limitations, such as simplified timestamp validation or local-only scope.
- A brief reflection describing how testing changed the project structure.

## 🧠 Common Failure Patterns To Watch

Testing months often fail in ordinary ways. Learners should actively review for these issues before calling the capstone finished.

| Failure Pattern | Why It Hurts | Better Habit |
|---|---|---|
| Treating tests as an afterthought | Bugs become harder to isolate and fix | Write tests as soon as a rule becomes important |
| One large script with print statements everywhere | Behavior is hard to prove and reuse | Keep calculation separate from terminal/file interaction |
| Coverage chasing without judgment | The number looks good while risky paths stay untested | Ask which behaviors would matter most if they broke |
| Logging full raw records | Private or noisy data leaks into output | Log counts, statuses, and safe summaries instead |
| Debugging by random edits | Root causes stay unclear | Reproduce, inspect the traceback, shrink the failing case, then fix |
| Tests with vague names | Future readers cannot see what promise broke | Name each test after the behavior it protects |
| Using real logs as sample data | Privacy and professionalism suffer | Use fictional fixtures with obvious fake content |

## 🧪 Suggested Assessment Rubric

Use this rubric when reviewing the Month 05 capstone or a learner's project reflection.

| Level | Description |
|---|---|
| Needs work | The project runs, but tests are thin, debugging notes are vague, or logging/report boundaries are mixed together. |
| Meets expectations | The analyzer has separated logic, meaningful tests, safe file handling, and a readable quality checklist. |
| Strong | The learner shows regression thinking, targeted debugging, privacy-safe logging, and clear explanation of testing tradeoffs. |
| Professional | The learner can defend why the project structure supports testing, what remains out of scope, and which risks are still only partially covered. |

## 👩‍🏫 Instructor Notes

- Encourage learners to debug from evidence. If they cannot explain the failing input and failing expectation, they are not done investigating.
- Review test names and fixture quality, not only whether `OK` appears in the terminal.
- Push for privacy-safe sample logs. Operational examples should feel realistic without looking like copied company data.
- Treat quality gates as habits, not as bureaucracy. The goal is to make future changes safer and faster.

## 🔗 Core References

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pdb` documentation](https://docs.python.org/3.14/library/pdb.html)
- [Python 3.14 `traceback` documentation](https://docs.python.org/3.14/library/traceback.html)
- [Python 3.14 Logging HOWTO](https://docs.python.org/3.14/howto/logging.html)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Coverage.py documentation](https://coverage.readthedocs.io/en/latest/)

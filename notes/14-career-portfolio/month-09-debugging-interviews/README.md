# Month 09: Debugging Interviews

## 🎯 Month Goal

By the end of this month, learners can handle beginner debugging interviews by calmly reproducing a bug, reading tracebacks, isolating state and edge cases, explaining a fix, adding a regression test, and generating a local practice debugging set without exposing private project details or pretending that practice alone proves hiring readiness.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Debugging interview mindset | Explain the problem before changing code. |
| 2 | Tracebacks and reproduction | Turn symptoms into a small repeatable case. |
| 3 | State, inputs, and edge cases | Find the smallest cause and test the boundary. |
| 4 | Practice set capstone | Generate local debugging prompts and review notes. |

## 📚 Lessons

1. `01-debugging-interview-mindset-and-problem-framing.md`
2. `02-reading-tracebacks-and-reproducing-bugs.md`
3. `03-isolating-state-inputs-and-edge-cases.md`
4. `04-explaining-fixes-and-regression-tests.md`
5. `05-local-debugging-practice-set-builder-with-python.md`
6. `06-practice-debugging-set-capstone.md`

## 🧪 Capstone

Build a **practice debugging set generator** that can:

- Store fictional debugging prompts as Python data structures.
- Validate symptom, reproduction steps, suspected cause, safety boundary, regression test idea, and explanation quality.
- Reject private markers, inflated claims, missing tests, and unsafe live-system instructions.
- Generate `generated/month09-career-debugging-set/debugging-practice-set.md` and `debugging-set-report.json`.
- Run deterministic `unittest` checks for clean, weak, unsafe, and inflated practice cards.

## 🧼 Quality Gates

- The learner can summarize a bug before proposing a fix.
- The learner can read a traceback from the bottom upward and identify the exception type.
- The learner can create a small reproduction case with fictional data.
- The learner can describe state, inputs, expected behavior, actual behavior, and edge cases.
- The learner can connect a fix to a regression test and explain limitations honestly.

## 🔗 Core References

- [Official Python 3.14 documentation: traceback](https://docs.python.org/3.14/library/traceback.html)
- [Official Python 3.14 documentation: pdb](https://docs.python.org/3.14/library/pdb.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: difflib](https://docs.python.org/3.14/library/difflib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)


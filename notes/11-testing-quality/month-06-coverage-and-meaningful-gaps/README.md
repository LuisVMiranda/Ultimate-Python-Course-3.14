# Month 06: Coverage And Meaningful Gaps

## 🎯 Month Goal

By the end of this month, you will be able to use coverage reports as a learning and review tool instead of treating the percentage as a trophy.

Month 05 showed how to test external boundaries with fakes and mocks. Month 06 asks a different professional question: after tests pass, what important behavior still has no test evidence?

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Coverage mental models | Explain line coverage, branch coverage, and why a number can mislead. |
| 2 | Meaningful gaps | Find missing edge cases, error paths, and security-sensitive behavior. |
| 3 | Reports and thresholds | Read local coverage output and set practical gates without chasing vanity. |
| 4 | Capstone | Improve a tested support utility by using coverage gaps to choose better tests. |

## Lessons

1. `01-what-coverage-can-and-cannot-prove.md`
2. `02-line-coverage-and-untested-branches.md`
3. `03-branch-coverage-and-decision-gaps.md`
4. `04-reading-reports-and-prioritizing-gaps.md`
5. `05-thresholds-exclusions-and-quality-signals.md`
6. `06-coverage-guided-improvements-capstone.md`

## Capstone

Build a small support-ticket triage utility, run focused tests against it, inspect what coverage would reveal, and add tests for the risky missing behavior. The capstone keeps all data fictional and local, avoids networking, and treats coverage as a guide for review decisions.

## Quality Gates

- Learner can explain why high coverage does not automatically mean high quality.
- Learner can identify line, branch, and error-path gaps.
- Learner can prioritize gaps by business risk, safety, and regression cost.
- Learner can use coverage reports without leaking private paths or data into public artifacts.
- Learner can set practical thresholds and justify exclusions.
- Learner can turn a coverage finding into a better test, not just a higher number.

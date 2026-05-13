# Month 11: Testing Automation Safely

## 🎯 Month Goal

By the end of this month, you will be able to test automation scripts without touching real customer files, sending real notifications, deleting real folders, or waiting for real clocks. You will build a mocked automation test suite that proves a workflow can plan work, block dangerous operations, record evidence, and run repeatably inside a safe test sandbox.

Testing automation safely is not about trusting a script less. It is about proving the script deserves trust before it touches real work.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Automation risk models | Identify side effects, blast radius, and test boundaries. |
| 2 | Test doubles and mocks | Replace files, clocks, transports, and command runners with controlled fakes. |
| 3 | Fixtures and destructive-operation guards | Build isolated workspaces and prove dangerous actions stay blocked. |
| 4 | Regression suite capstone | Assemble a mocked suite for a realistic automation workflow. |

## Lessons

1. `01-risk-models-for-testing-automation.md`
2. `02-test-doubles-for-files-clocks-and-transports.md`
3. `03-mocking-external-boundaries-with-unittest-mock.md`
4. `04-fixtures-sandboxes-and-destructive-operation-guards.md`
5. `05-regression-suites-for-automation-workflows.md`
6. `06-mocked-automation-test-suite-capstone.md`

## Capstone

Build a mocked automation test suite for a workspace cleanup workflow. The suite will:

- separate planning from applying side effects;
- use a fake filesystem manifest instead of scanning private folders;
- require an explicit apply flag before mutations;
- block filesystem roots and paths outside the approved workspace;
- use mocked clocks and notifier transports;
- record JSON evidence for each run;
- test dry-run, apply, blocked, and regression scenarios;
- keep tests fast enough for normal development.

## Quality Gates

- Learner can name the risky side effects in an automation workflow before testing it.
- Learner can use test doubles instead of real external services.
- Learner can use `unittest.mock` where patching is clearer than hand-built fakes.
- Learner can build fixtures that do not leak private data or mutate real folders.
- Learner can test destructive-operation guards, idempotency, and report contracts.
- Learner can keep answer keys pointer-only and avoid full beginner solutions.

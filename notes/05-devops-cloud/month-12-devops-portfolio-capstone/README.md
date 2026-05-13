# Month 12: DevOps Portfolio Capstone

## 🎯 Month Goal

By the end of this month, you will be able to assemble a small but professional cloud operations toolkit that ties together environment checks, configuration validation, inventory summaries, health checks, redaction, evidence bundles, tests, and operator handoff documentation.

Months 01 through 11 taught the separate skills. Month 12 turns them into portfolio evidence: a tool that is scoped, reviewable, safe to run on local fixtures, and clear enough for another engineer to evaluate.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Capstone scope and contracts | Define the toolkit's command surface, inputs, outputs, and safety boundaries. |
| 2 | Project structure and configuration | Build a maintainable local project layout with validation and clear commands. |
| 3 | Collectors, health checks, and reports | Combine fake inventory, service health, and status summaries into stable outputs. |
| 4 | Evidence, tests, packaging, and portfolio handoff | Create redacted evidence bundles, tests, README guidance, and review-ready artifacts. |

## Lessons

1. `01-capstone-scope-and-operator-contracts.md`
2. `02-project-structure-config-and-command-surface.md`
3. `03-collectors-health-checks-and-safe-status-reports.md`
4. `04-evidence-bundles-logs-and-redaction-review.md`
5. `05-testing-packaging-and-portfolio-handoff.md`
6. `06-cloud-operations-toolkit-capstone.md`

## Capstone

Build a cloud operations toolkit. The project will:

- read fake cloud resources, service checks, and local run configuration;
- validate paths, environments, timeouts, and approval-free read-only behavior;
- generate deterministic Markdown and JSON status reports;
- redact sensitive log-like values before creating evidence bundles;
- package only approved generated files into a ZIP artifact;
- include tests for validation, status rules, redaction, bundling, and command behavior;
- include portfolio handoff notes explaining what the project proves.

## Quality Gates

- Learner can explain the toolkit's operational purpose and non-goals.
- Learner can keep command behavior read-only and bounded by local fixtures.
- Learner can separate collection, decision logic, reporting, bundling, and CLI parsing.
- Learner can prove behavior with standard-library tests.
- Learner can present the project as credible junior DevOps/platform portfolio evidence.

## 🔗 Core References

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: logging](https://docs.python.org/3.14/library/logging.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)

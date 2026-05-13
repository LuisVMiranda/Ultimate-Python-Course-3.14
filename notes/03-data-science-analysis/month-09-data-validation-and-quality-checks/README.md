# Month 09: Data Validation And Quality Checks

## 🎯 Month Goal

By the end of this month, learners can turn raw tabular data into checked, explainable, and monitorable data inputs. They will define data contracts, validate schemas and business rules, produce quality reports, and build a data quality monitor that catches risky data before it reaches a dashboard or decision.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Validation mindset and data contracts | Describe what a dataset must contain before trusting it |
| 2 | Schema, type, missingness, and duplicates | Write reusable checks for common data defects |
| 3 | Business rules, cross-field checks, and thresholds | Separate fatal errors from warnings that require review |
| 4 | Quality reporting and monitoring | Build a repeatable data quality monitor capstone |

## Lessons

1. `01-data-validation-mental-models-and-contracts.md`
2. `02-schema-columns-and-type-checks.md`
3. `03-missing-values-duplicates-and-category-rules.md`
4. `04-business-rules-cross-field-checks-and-thresholds.md`
5. `05-quality-reports-and-monitoring-workflows.md`
6. `06-data-quality-monitor-capstone.md`

## Capstone

Learners build a data quality monitor for a synthetic customer support dataset. The monitor validates required columns, duplicate IDs, missing values, allowed categories, numeric ranges, cross-field rules, private-field exposure risk, warning thresholds, Markdown reporting, JSON evidence, and automated `unittest` coverage.

## Quality Gates

- Learner can explain why validation belongs before analysis.
- Learner can write schema, missingness, duplicate, category, range, and cross-field checks.
- Learner can classify findings as errors or warnings.
- Learner can produce privacy-aware quality reports without exposing raw customer records.
- Learner can test both passing and failing validation paths.

# Month 06: Pipelines, Preprocessing, And Reproducibility

## 🎯 Month Goal

By the end of this month, you will be able to turn a one-off ML experiment into a retrainable workflow. You will build scikit-learn pipelines, keep preprocessing inside the training process, record reproducibility settings, test model artifacts, and explain when a pipeline is safe enough to share as portfolio evidence.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Pipeline mental models and leakage prevention | Explain why preprocessing belongs inside the pipeline |
| 2 | Numeric and categorical preprocessing | Build a `ColumnTransformer` for mixed feature tables |
| 3 | Reproducible retraining workflow | Record data versions, random states, metrics, and reports |
| 4 | Testing, artifact safety, and capstone packaging | Produce a retrainable pipeline with review evidence |

## Lessons

1. `01-pipelines-as-repeatable-workflows.md`
2. `02-column-transformers-for-mixed-features.md`
3. `03-retraining-workflows-and-data-contracts.md`
4. `04-reproducible-experiments-and-random-state.md`
5. `05-pipeline-tests-and-artifact-safety.md`
6. `06-retrainable-ml-pipeline-capstone.md`

## Capstone

Build a retrainable support-ticket escalation pipeline. The capstone must validate input rows, preprocess numeric and categorical features, train inside a scikit-learn pipeline, evaluate against a held-out validation set, and export a JSON training report with feature contract, split policy, metrics, artifact risks, and next steps.

## Quality Gates

- Learner can explain why fitting preprocessing before splitting data causes leakage.
- Learner can build a pipeline that handles numeric and categorical fields consistently.
- Learner can record random seeds, data versions, feature names, and validation metrics.
- Learner can test pipeline behavior before trusting a saved report.
- Learner can discuss model persistence risks without publishing private data or unsafe artifacts.


# Month 10: Dashboards And Lightweight Apps

## 🎯 Month Goal

By the end of this month, learners can turn checked analysis outputs into a small, trustworthy KPI dashboard. They will design audience-focused metrics, validate dashboard inputs, generate static HTML artifacts, control refresh cost, protect private data, and test a lightweight dashboard builder.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Dashboard thinking and KPI selection | Choose metrics that match a decision |
| 2 | Data contracts and metric models | Validate inputs before rendering |
| 3 | Static HTML dashboard generation | Build shareable dashboard artifacts |
| 4 | Refresh, performance, privacy, and capstone | Ship a tested KPI dashboard builder |

## Lessons

1. `01-dashboard-thinking-kpis-and-audience.md`
2. `02-dashboard-data-contracts-and-metric-models.md`
3. `03-building-static-html-kpi-dashboard.md`
4. `04-refresh-cycles-caching-and-performance-budgets.md`
5. `05-privacy-accessibility-and-publication-boundaries.md`
6. `06-kpi-dashboard-capstone.md`

## Capstone

Learners build a KPI dashboard generator for synthetic support and sales data. The capstone validates the input contract, computes aggregate metrics, avoids private-row exposure, writes HTML and JSON artifacts, records refresh metadata, and tests both successful and unsafe dashboard paths.

## Quality Gates

- Learner can explain the decision each dashboard metric supports.
- Learner can separate raw data, metric calculation, rendering, and publication rules.
- Learner can generate a static HTML dashboard without unsafe string injection.
- Learner can set refresh and performance budgets for repeatable reporting.
- Learner can test dashboard metrics, privacy rules, and generated artifact structure.

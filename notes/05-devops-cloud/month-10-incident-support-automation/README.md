# Month 10: Incident Support Automation

## 🎯 Month Goal

By the end of this month, you will be able to build small Python tools that collect incident evidence safely, redact sensitive details, summarize timelines, write reviewable bundles, and support responders without touching production systems directly during practice.

Months 01 through 09 taught runtime context, configuration, filesystem safety, containers, CI/CD, cloud inventory, dry-run infrastructure changes, observability, and deployment rollback thinking. Month 10 uses those skills during incidents, where speed matters but uncontrolled automation can make a bad situation worse.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Incident support mental models | Explain incident roles, severity, evidence, timelines, and safety boundaries. |
| 2 | Evidence collection and redaction | Collect bounded local fixtures and remove secrets before writing bundles. |
| 3 | Timeline and summary reports | Turn log events into a readable incident timeline and handoff note. |
| 4 | Triage bundle collector capstone | Build and test a CLI that packages safe evidence for responders. |

## Lessons

1. `01-incident-support-mental-models-and-safety-boundaries.md`
2. `02-collecting-bounded-evidence-from-local-fixtures.md`
3. `03-redaction-privacy-and-bundle-manifests.md`
4. `04-building-timelines-and-incident-summaries.md`
5. `05-triage-collector-cli-design.md`
6. `06-triage-bundle-collector-capstone.md`

## Capstone

Build a triage bundle collector. The project will:

- accept an incident ID, severity, input folder, output folder, and maximum file size;
- refuse unsafe paths and unsupported severities;
- read only allowlisted local fixture files;
- redact tokens, authorization headers, passwords, and private host details;
- write a JSON manifest, Markdown timeline, redacted evidence files, and a ZIP bundle;
- produce deterministic tests for validation, redaction, bounded reads, timeline ordering, and bundle contents.

## Quality Gates

- Learner can explain how incident support automation differs from normal reporting.
- Learner can collect evidence without reading arbitrary files or leaking secrets.
- Learner can keep output deterministic enough for tests and responder review.
- Learner can summarize incident timelines without pretending correlation proves root cause.
- Learner can package evidence with manifests, checksums, and operator handoff notes.

